"""Domain -> ExpertSpec lookup. The single place that knows the roster."""

# EXPERTS: dict[Domain, ExpertSpec] built by importing each <domain>.py SPEC
#
# get(domain) -> Expert          (constructed from the spec)
# roster() -> [(domain, title, mandate)]
#   fed to the Mayor at dispatch so it knows what each seat can answer
#
# Adding a ninth committee member = one new <domain>.py + one entry here
# + one Domain enum value. Nothing else in the system should need to change.
