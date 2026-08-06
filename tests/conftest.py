"""Shared fixtures."""

# fake_llm       -> FakeLLMClient, canned responses keyed by role, records calls
# fake_sources   -> DataSources returning fixture rows, no network
# sample_request -> CitizenRequest("What should we build on this empty downtown parcel?")
# sample_briefs  -> 8 ExpertBriefs with deliberate conflicts baked in, so debate
#                   and verdict can be tested without running research
# settings       -> Settings override, structured_mode parametrized across all three
