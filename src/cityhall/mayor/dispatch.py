"""Phase 2 — the Mayor's Dispatch. Citizen question -> scoped tasks per domain."""

# analyze(request) -> Dispatch
#   prompt: prompts/mayor_dispatch.md + the roster from council.registry
#           (each expert's mandate, so the Mayor knows what each seat can answer)
#   model: Role.MAYOR — hardest reasoning in the system, use the biggest model
#   structured output -> Dispatch
#
# The Mayor must decide WHICH experts to convene, not reflexively all eight.
#   "which intersections need traffic lights retimed" -> transportation lead,
#       public_works + economist supporting; developer/attorney likely irrelevant
#   "what should we build on this parcel" -> nearly the full committee
# Record skipped domains in dispatch.excluded with a reason — an empty seat should
# be a visible choice, not an accident.
#
# Each Task.question must be answerable from that domain ALONE. If the Mayor asks
# the Transportation expert about zoning, that expert will guess, and a confident
# guess is the failure mode this whole architecture exists to avoid.
#
# Validate before returning: no duplicate domains, >=1 task, every domain in
# the registry, tasks capped at settings.max_experts.
