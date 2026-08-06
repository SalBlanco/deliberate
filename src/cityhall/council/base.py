"""What every committee member is. One class, eight configurations."""

# ExpertSpec (data only — each <domain>.py file declares one):
#   domain, title, mandate (one line, shown to the Mayor at dispatch)
#   system_prompt   : persona + what this expert refuses to opine on
#   focus_areas[]   : the questions this seat exists to answer
#   source_ids[]    : which DataSources it may touch (see datasources/registry)
#   tool_names[]    : which tools it gets exposed
#   biases[]        : the profession's known blind spots, stated in-prompt so the
#                     expert argues its corner honestly instead of pretending
#                     to be neutral. an advocate who admits its angle is more
#                     useful in debate than one performing objectivity
#
# Expert(spec):
#
#   research(task) -> ExpertBrief
#     build messages: system_prompt + jurisdiction + task.question
#                     + prompts/expert_system.md (shared house rules)
#     run_tool_loop with this spec's tools -> gather evidence
#     complete_structured -> ExpertBrief
#     post-check: every Finding needs >=1 Citation. an uncited claim gets
#       demoted to confidence=low or moved into unknowns[]. this check is the
#       main defense against a small model asserting plausible city facts
#       it never actually looked up
#
#   respond(own_brief, other_briefs, round_index) -> DebateTurn
#     read the others, agree where warranted, object where the evidence conflicts
#     stay in domain: object to a claim's substance, not to another expert's
#     conclusion about a field that isn't yours
#     may set revised_stance if genuinely persuaded
#
# load_prompt(domain) -> read prompts/ file, interpolate jurisdiction + date
