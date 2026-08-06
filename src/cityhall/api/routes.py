"""Endpoints."""

# POST /api/deliberate          -> run pipeline, return CouncilSession (blocking)
# POST /api/deliberate/stream   -> same, but SSE. what the front-end should use;
#                                  a full run is minutes, not seconds
# GET  /api/sessions/{id}       -> stored CouncilSession
# GET  /api/sessions            -> recent runs, for a history sidebar
# GET  /api/committee           -> the roster (domain, title, mandate)
#                                  lets the UI render seats before any run starts
# GET  /api/health              -> model server reachable? which sources are live?
#
# Notes:
#   - accept the request, hand back a session_id immediately, run in the
#     background. never make the browser hold a connection for the whole run
#   - a failed expert is a 200 with that seat marked failed, not a 500. partial
#     committees still produce a useful verdict
