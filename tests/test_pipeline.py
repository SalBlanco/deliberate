"""End-to-end pipeline, against a fake LLM."""

# fixture: FakeLLMClient returning canned completions per role, so tests run
# with no model server. this is the fixture everything else depends on — build
# it first.
#
# - full run produces a CouncilSession with dispatch, briefs, deliberation, verdict
# - one expert raising -> that seat marked failed, run still completes
# - every expert failing -> verdict still produced, confidence low, seats in
#   open_questions
# - on_event fires in the expected order
# - usage accounting sums per phase
