"""Phase 5 — the Final Verdict. Briefs + debate -> one balanced recommendation."""

# synthesize(request, dispatch, briefs, deliberation) -> Verdict
#   prompt: prompts/mayor_verdict.md
#   input: the original question, every brief, the full debate transcript,
#          and which seats were left empty
#   model: Role.MAYOR
#   structured output -> Verdict
#
# The Mayor's actual job is deliberation.unresolved — the conflicts the committee
# could NOT settle. Everything else is summarization. Weigh those explicitly.
#
# Requirements on the output:
#   - answer the citizen's question first, in plain language, before rationale
#   - every recommendation names what is being given up (key_tradeoffs).
#     no stated cost = a sales pitch, not advice
#   - overridden experts get recorded in dissent[], attributed to their domain,
#     so the citizen can judge the call themselves
#   - confidence must reflect the briefs. if half the committee reported unknowns,
#     the verdict is not "high"
#   - empty seats and failed experts surface in open_questions[]
#
# Consider a cheap self-check pass: re-read the verdict against the briefs and
# flag any claim that appears in neither. Small models fabricate reconciling
# details when asked to synthesize conflicting inputs.
