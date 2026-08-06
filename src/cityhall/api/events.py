"""SSE transcript stream."""

# The run is slow and the interesting part is watching it happen — city hall as
# it deliberates. Emit progress, not just the result.
#
# Event types:
#   phase_start        {phase}
#   dispatch_ready     {Dispatch}          -> UI lights up the convened seats
#   expert_started     {domain}
#   tool_called        {domain, tool, args}      -> "Transportation is querying
#                                                    traffic counts..."
#   expert_finding     {domain, Finding}         -> stream findings as they land
#   expert_brief_ready {ExpertBrief}
#   expert_failed      {domain, error}
#   round_start        {index}
#   debate_turn        {DebateTurn}              -> the money shot for a demo
#   verdict_ready      {Verdict}
#   done               {session_id}
#   error              {message}
#
# pipeline takes an on_event callback and knows nothing about HTTP; this module
# adapts callback -> asyncio.Queue -> EventSourceResponse
#
# heartbeat every ~15s or proxies will drop an idle connection mid-research
