"""The contract every connector implements."""

# DataSource protocol:
#   source_id     : str, stable — this is what lands in Citation.source_id
#   name          : human label for the transcript
#   available()   : bool — is it configured and reachable? drives graceful skip
#   query(**params) -> SourceResult
#
# SourceResult:
#   records[]     : the raw rows/features
#   summary       : str — compact text the model actually reads
#   citation      : Citation (locator = the URL or query that produced this)
#   truncated     : bool
#   error         : str | None
#
# Rules for all connectors:
#   - NEVER raise into the tool loop. return SourceResult(error=...) so the expert
#     can reason about the gap and disclose it in unknowns[]
#   - always populate `citation`. an uncited record is unusable downstream
#   - summarize before returning. 500 raw GeoJSON features will bury a small
#     model's context; return counts, ranges, and the handful of relevant rows
#   - cache to data/cache/ keyed by (source_id, params). demos re-run constantly
#     and rate limits are real
