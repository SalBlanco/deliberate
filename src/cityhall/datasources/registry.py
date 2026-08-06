"""Which sources each domain is allowed to touch."""

# SOURCES: dict[source_id, DataSource]
# DOMAIN_SOURCES: dict[Domain, [source_id]]
#
# for_domain(domain) -> [DataSource]  (available() only)
#
# The allowlist is a feature, not bookkeeping: scoping each expert to its own
# sources is what makes the briefs genuinely independent. If every expert can
# query everything, they converge on the same evidence and the deliberation
# has nothing to work with.
#
# health_check() -> {source_id: available}
#   run at startup; log what's missing. a demo where half the sources are
#   silently unconfigured looks like a model problem and isn't.
