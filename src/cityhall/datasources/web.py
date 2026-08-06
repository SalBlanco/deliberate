"""Web search and fetch, domain-scoped."""

# There is no server-side web tool when you're running open models — this is
# ours to build. Two pieces:
#
# search(query, allowed_domains=None, k=5) -> [title, url, snippet]
#   provider behind settings.search_provider:
#     searxng   self-hosted, no key, no quota          [default]
#     brave     API key, good quality
#     tavily    API key, returns pre-extracted content
#
# fetch(url) -> text + Citation
#   httpx GET -> readability-style extraction -> truncate to a token budget
#   if the page is long, summarize with Role.UTILITY (the cheap model) before
#   returning. never hand 40k tokens of a council agenda to an expert
#
# ALLOWLISTS per domain — this matters more than it looks. Unscoped web search
# is where a municipal expert picks up a blog post about a different city and
# reports it as local fact.
#   attorney         -> municode.com, *.state.<st>.us, casetext, courtlistener
#   transportation   -> the MPO, the transit agency, DOT
#   environmentalist -> fema.gov, noaa.gov, epa.gov, usgs.gov
#   energy           -> eia.gov, nrel.gov, the serving utility, the PSC
#   all              -> the city's own domain, the county's, local news
#
# Notes:
#   - cache aggressively to data/cache/web/; the same council agenda gets fetched
#     by three experts in one run
#   - robots.txt, a real user agent, and a per-host rate limit
#   - record fetch date in the citation. "as of" matters for city facts
