"""Search and fetch tools, bound per committee member.

Tools are built by a factory rather than declared at module scope, because each
expert gets a different source allowlist closed over in its own tool instances.

The factory also returns a `retrieved` set. Only URLs that actually came back
from search (as result hrefs) or were successfully fetched are recorded there —
the citation enforcer in the expert node checks against that set, so a model
cannot launder a URL that merely appeared in page text.
"""

from __future__ import annotations

import logging
from typing import Any
from urllib.parse import urlparse

import httpx
from langchain_core.tools import StructuredTool

from cityhall.config import get_settings
from cityhall.research.sources import allowed_domains, host_allowed, normalize_url
from cityhall.schemas import Domain

log = logging.getLogger(__name__)

_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) deliberate-cityhall/0.1"

#: DuckDuckGo queries get long with many `site:` clauses; batch to stay under
#: practical query-length limits without silently dropping allowlisted hosts.
_SITE_BATCH = 6

#: Shared HTTP client — eight experts fan out and each may fetch several pages.
_http: httpx.Client | None = None


def _client() -> httpx.Client:
    global _http
    if _http is None or _http.is_closed:
        _http = httpx.Client(
            timeout=20.0,
            follow_redirects=True,
            headers={"User-Agent": _UA},
        )
    return _http


def _trace(domain: Domain, line: str) -> None:
    """Show research as it happens.

    Experts run concurrently, so lines from different seats interleave — the
    domain tag is what makes the stream readable. Printed rather than logged so
    it survives regardless of the caller's logging setup.
    """
    if get_settings().show_research:
        print(f"    [{domain.value}] {line}", flush=True)


def _site_filter(domains: list[str]) -> str:
    """DuckDuckGo OR-group restricting results to the given hosts."""
    return "(" + " OR ".join(f"site:{d}" for d in domains) + ")"


def _ddg_text(query: str, max_results: int) -> list[dict[str, Any]]:
    """One DuckDuckGo text search. Isolated so failures stay local."""
    from ddgs import DDGS

    with DDGS() as ddgs:
        return list(ddgs.text(query, max_results=max_results))


def _href(result: dict[str, Any]) -> str:
    return (result.get("href") or result.get("link") or "").strip()


def _dedupe_results(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for r in results:
        href = _href(r)
        key = normalize_url(href) if href else str(r.get("title", ""))
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def _format_results(results: list[dict[str, Any]]) -> str:
    lines = [
        f"[{i}] {r.get('title', '(untitled)')}\n"
        f"    url: {_href(r)}\n"
        f"    {(r.get('body') or '')[:300]}"
        for i, r in enumerate(results, 1)
    ]
    return "\n".join(lines)


def _search(
    query: str,
    domain: Domain,
    retrieved: set[str],
) -> str:
    """Search this expert's allowlisted sources.

    Always filters results to the allowlist. A widened query (no `site:`) is
    used only as a recall boost when strict site-scoped searches miss — off-
    allowlist hits are discarded, never cited.
    """
    s = get_settings()
    allow = allowed_domains(domain)
    per_query = s.search_results_per_query

    _trace(domain, f'search: "{query}"')

    # 1. Strict site: batches covering the full allowlist (no silent truncation).
    batched: list[dict[str, Any]] = []
    try:
        for i in range(0, len(allow), _SITE_BATCH):
            chunk = allow[i : i + _SITE_BATCH]
            attempt = f"{query} {_site_filter(chunk)}"
            batched.extend(_ddg_text(attempt, per_query))
    except Exception as exc:
        log.warning("search failed (%s): %s", domain, exc)
        _trace(domain, f"  ! search unavailable: {exc}")
        return f"Search unavailable: {exc}. Report this gap in your unknowns."

    results = [
        r for r in _dedupe_results(batched) if host_allowed(_href(r), allow)
    ]

    # 2. Widen the query terms for recall, still filter to allowlisted hosts.
    if not results:
        _trace(domain, "  ...no hits on site: filters, widening query (allowlist still enforced)")
        try:
            widened = _ddg_text(
                f"{query} {s.city} {s.county} County {s.state}",
                per_query,
            )
        except Exception as exc:
            log.warning("widened search failed (%s): %s", domain, exc)
            _trace(domain, f"  ! search unavailable: {exc}")
            return f"Search unavailable: {exc}. Report this gap in your unknowns."
        results = [
            r for r in _dedupe_results(widened) if host_allowed(_href(r), allow)
        ]
        dropped = sum(1 for r in widened if _href(r) and not host_allowed(_href(r), allow))
        if dropped:
            _trace(domain, f"  (dropped {dropped} off-allowlist hit(s))")

    if not results:
        _trace(domain, "  (no results on allowed sources)")
        return (
            "No results on your allowed official sources. Do not guess — record "
            "this in your unknowns, or try a different query with more specific terms."
        )

    for r in results:
        href = _href(r)
        if href:
            retrieved.add(normalize_url(href))
            _trace(domain, f"  -> {href}")

    return _format_results(results)


def _fetch(url: str, domain: Domain, retrieved: set[str]) -> str:
    """Retrieve one page from an allowlisted host and reduce it to readable text."""
    s = get_settings()
    allow = allowed_domains(domain)
    url = url.strip()

    if not url:
        return "No URL given."

    # Reject anything outside the seat's sources before spending a request.
    if not host_allowed(url, allow):
        host = urlparse(url).hostname or "(unparseable)"
        _trace(domain, f"  ! blocked off-allowlist fetch: {host}")
        return (
            f"Blocked: {url} is outside your allowed sources "
            f"({', '.join(allow)}). Do not cite this page. Search again or pick "
            "a URL that search_sources actually returned."
        )

    _trace(domain, f"read: {url}")
    try:
        resp = _client().get(url)
        resp.raise_for_status()
        raw = resp.text
    except Exception as exc:
        _trace(domain, f"  ! could not read: {exc}")
        return f"Could not fetch {url}: {exc}. Do not cite this page."

    # Final URL after redirects must still be on the allowlist.
    final = str(resp.url)
    if not host_allowed(final, allow):
        _trace(domain, f"  ! redirect left allowlist: {final}")
        return (
            f"Fetch of {url} redirected to {final}, which is outside your allowed "
            "sources. Do not cite either URL."
        )

    try:
        import trafilatura

        text = trafilatura.extract(raw, include_comments=False, include_tables=True)
    except Exception:
        text = None

    # Record the URL we asked for and the final URL — either is a valid cite.
    retrieved.add(normalize_url(url))
    retrieved.add(normalize_url(final))

    if not text:
        return (
            f"Fetched {url} but could not extract readable text (likely a PDF, a "
            "map viewer, or a JavaScript app). Cite it only for what the search "
            "snippet already told you."
        )

    if len(text) > s.fetch_char_limit:
        text = text[: s.fetch_char_limit] + "\n...[truncated]"
    return f"Content of {final}:\n\n{text}"


def make_research_tools(
    domain: Domain,
) -> tuple[list[StructuredTool], set[str]]:
    """Build the two research tools scoped to one committee member's sources.

    Returns `(tools, retrieved)`. `retrieved` is filled as the tools run with
    every citeable URL this seat actually obtained.
    """
    domains = allowed_domains(domain)
    sources_sentence = ", ".join(domains)
    retrieved: set[str] = set()

    search_tool = StructuredTool.from_function(
        func=lambda query: _search(query, domain, retrieved),
        name="search_sources",
        description=(
            "Search official sources for your field. Call this before making any "
            "factual claim. Your sources are: "
            f"{sources_sentence}. "
            "Pass a plain search phrase — do NOT include 'site:' operators, that "
            "is added for you. "
            'Example: search_sources(query="Hialeah flood zone AE base flood elevation")'
        ),
    )

    fetch_tool = StructuredTool.from_function(
        func=lambda url: _fetch(url, domain, retrieved),
        name="fetch_page",
        description=(
            "Retrieve the full text of one URL returned by search_sources. Use it "
            "when a snippet looks relevant but lacks the specific number, date, or "
            "code section you need. Only URLs on your allowed sources will succeed. "
            'Example: fetch_page(url="https://www.hialeahfl.gov/...")'
        ),
    )

    return [search_tool, fetch_tool], retrieved
