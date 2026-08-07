"""Allowlist matching, search batching, and fetch gating."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from cityhall.research.sources import (
    allowed_domains,
    host_allowed,
    normalize_url,
)
from cityhall.research.tools import _fetch, _search, _site_filter
from cityhall.schemas import Domain


def test_normalize_url_strips_www_and_trailing_slash():
    assert normalize_url("https://www.HialeahFL.gov/Budget/") == (
        "https://hialeahfl.gov/budget"
    )


def test_host_allowed_exact_and_subdomain():
    allow = ["hialeahfl.gov", "msc.fema.gov"]
    assert host_allowed("https://www.hialeahfl.gov/x", allow)
    assert host_allowed("https://gis.hialeahfl.gov/map", allow)
    assert host_allowed("https://msc.fema.gov/portal", allow)
    assert not host_allowed("https://fema.gov/portal", allow)  # parent ≠ child
    assert not host_allowed("https://planningblog.com/hialeah", allow)


def test_environmentalist_allowlist_includes_local_and_fema():
    allow = allowed_domains(Domain.ENVIRONMENTALIST)
    for host in ("hialeahfl.gov", "miamidade.gov", "msc.fema.gov", "sfwmd.gov"):
        assert host in allow


def test_site_filter_covers_full_allowlist_via_batches():
    """Regression: a hard limit of 6 used to drop hialeahfl.gov for this seat."""
    allow = allowed_domains(Domain.ENVIRONMENTALIST)
    assert len(allow) > 6

    covered: set[str] = set()
    batch = 6
    for i in range(0, len(allow), batch):
        chunk = allow[i : i + batch]
        clause = _site_filter(chunk)
        for d in chunk:
            assert f"site:{d}" in clause
            covered.add(d)
    assert covered == set(allow)


def test_fetch_blocks_off_allowlist_url():
    retrieved: set[str] = set()
    result = _fetch("https://random-planning-blog.com/hialeah", Domain.ATTORNEY, retrieved)
    assert "Blocked" in result
    assert retrieved == set()


def test_fetch_records_allowlisted_url(monkeypatch):
    retrieved: set[str] = set()

    resp = MagicMock()
    resp.raise_for_status = MagicMock()
    resp.text = "<html><body><p>Hialeah Code § 98-1</p></body></html>"
    resp.url = "https://library.municode.com/fl/hialeah/codes/code_of_ordinances"

    client = MagicMock()
    client.get.return_value = resp
    monkeypatch.setattr("cityhall.research.tools._client", lambda: client)

    fake_traf = MagicMock()
    fake_traf.extract.return_value = "Hialeah Code § 98-1"
    with patch.dict("sys.modules", {"trafilatura": fake_traf}):
        result = _fetch(
            "https://library.municode.com/fl/hialeah/codes/code_of_ordinances",
            Domain.ATTORNEY,
            retrieved,
        )

    assert "Hialeah Code" in result
    assert any("library.municode.com" in u for u in retrieved)


def test_search_drops_off_allowlist_hits_on_widen():
    retrieved: set[str] = set()

    def fake_ddg(query: str, max_results: int):
        if "site:" in query:
            return []  # force widen path
        return [
            {
                "title": "Blog",
                "href": "https://austin-planning.blog/flood",
                "body": "about Austin",
            },
            {
                "title": "FEMA",
                "href": "https://www.fema.gov/flood-maps",
                "body": "FIRMs",
            },
        ]

    with patch("cityhall.research.tools._ddg_text", side_effect=fake_ddg):
        with patch("cityhall.research.tools.get_settings") as gs:
            settings = MagicMock()
            settings.search_results_per_query = 5
            settings.city = "Hialeah"
            settings.county = "Miami-Dade"
            settings.state = "FL"
            settings.show_research = False
            gs.return_value = settings
            out = _search("flood zones", Domain.ENVIRONMENTALIST, retrieved)

    assert "austin-planning.blog" not in out
    assert "fema.gov" in out
    assert all("austin" not in u for u in retrieved)
    assert any("fema.gov" in u for u in retrieved)
