"""Which sources each domain is allowed to touch.

Not wired yet. Live research currently uses the web allowlists in
`cityhall.research.sources` (DuckDuckGo + fetch). When ArcGIS / Socrata /
Census / local-document connectors land here, `make_research_tools` should
expose them alongside search/fetch — not replace the allowlist.

Planned shape:
  SOURCES: dict[source_id, DataSource]
  DOMAIN_SOURCES: dict[Domain, [source_id]]
  for_domain(domain) -> [DataSource]  (available() only)
  health_check() -> {source_id: available}
"""
