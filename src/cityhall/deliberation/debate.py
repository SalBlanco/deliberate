"""Multi-round cross-examination between experts."""

# run(briefs, rounds=settings.debate_rounds) -> Deliberation
#
#   for each round:
#     every expert sees: its own brief + all other briefs + prior rounds
#     expert.respond(...) -> DebateTurn  (agreements, objections, tradeoffs)
#     run experts in parallel within a round; rounds are sequential
#
#   after the rounds:
#     consensus[]  = claims no expert objected to
#     unresolved[] = objections nobody conceded. THIS IS THE OUTPUT THAT MATTERS —
#                    it is the entire input to the Mayor's real decision
#
# Round shape:
#   round 1: react to the briefs. surface direct conflicts.
#   round 2: respond to objections against you. concede or defend.
#   2 rounds is usually enough. by round 3 open models start restating round 2
#   in new words, which reads like deliberation and isn't. cap it and check.
#
# Context pressure is the real constraint here. Eight full briefs plus a growing
# transcript will blow a 32k window by round 2. Options, cheapest first:
#   - feed each expert only briefs it has an actual stake in (the pairs table below)
#   - pass headline + stance + top findings, not whole briefs
#   - summarize prior rounds instead of replaying them verbatim
#
# Natural conflict pairs — seed round 1 with these rather than an all-to-all
# broadcast, which produces polite agreement and burns tokens:
#   developer          <-> environmentalist   (buildable area vs flood risk)
#   developer          <-> resident_advocate  (new units vs displacement)
#   economist          <-> resident_advocate  (tax base vs affordability)
#   transportation     <-> environmentalist   (road capacity vs impervious surface)
#   public_works       <-> developer          (capacity vs project scale)
#   attorney           <-> everyone           (process constrains every option)
#   energy             <-> economist          (upgrade cost, who pays)
#
# Watch for sycophancy: smaller open models agree with whatever they read last.
# If a round produces zero objections, that is a bug, not consensus — check
# whether the prompt is inviting disagreement strongly enough before trusting it.
