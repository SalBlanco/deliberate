"""Drives the five phases. This module names every seam in the system — start here."""

# run(request, on_event?) -> CouncilSession
#
#   1. DISPATCH
#      dispatch = mayor.dispatch.analyze(request)
#      -> which domains are relevant, and what each is being asked
#
#   2. RESEARCH  (parallel — this is the latency floor of the whole run)
#      asyncio.gather over dispatch.tasks:
#          council.registry.get(task.domain).research(task)
#      each expert independently queries its own sources -> ExpertBrief
#      one expert failing must NOT sink the run: collect exceptions, mark that
#      domain absent, and tell the Mayor which seat is empty
#
#   3. DELIBERATION
#      deliberation = deliberation.debate.run(briefs, rounds=settings.debate_rounds)
#      experts read each other's briefs and respond
#
#   4. VERDICT
#      verdict = mayor.verdict.synthesize(request, dispatch, briefs, deliberation)
#
#   5. PERSIST
#      store.transcript.save(session)
#
# on_event callback fires at every phase boundary and every expert completion,
# so api/events.py can stream progress without pipeline knowing about HTTP
#
# accumulate token usage per phase into session.usage — with 8 experts x N rounds
# the cost is dominated by research, and you want that visible
