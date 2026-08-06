"""Save and load CouncilSessions."""

# save(session)         -> data/sessions/{session_id}.json
# load(session_id)      -> CouncilSession
# list_recent(n=20)     -> [session_id, question, created_at, verdict headline]
#
# JSON on disk is right for a hackathon: zero setup, and a saved run is a fixture
# you can replay into the UI without burning GPU minutes during a demo.
#
# Swap for sqlite/postgres later if runs need querying. The interface is three
# functions specifically so that swap is contained.
#
# Also persist the raw model exchanges alongside the session — when an expert
# produces something strange, the prompt that caused it is the thing you need.
