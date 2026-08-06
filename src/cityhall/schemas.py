"""Every object that crosses a phase boundary. Also the JSON schemas handed to the
model for structured output, so field descriptions are prompt text."""

# enum Domain = developer | transportation | environmentalist | economist
#             | attorney | resident_advocate | public_works | energy
# enum Stance = support | support_with_conditions | neutral
#             | oppose_unless_mitigated | oppose
# enum Confidence = high | medium | low
#
# --- phase 1: request ---
# CitizenRequest: question, location?, jurisdiction?, session_id
#
# --- phase 2: dispatch ---
# Task: domain, question (scoped to that domain), rationale, priority 1-3
# Dispatch: interpretation, decision_type, tasks[], excluded{domain: why}
#
# --- phase 3: research ---
# Citation: source_id, title, locator (url/path+page/dataset), excerpt, retrieved_at
# Finding: claim, confidence, citations[], caveat
# ExpertBrief: domain, stance, headline, findings[], risks[], conditions[], unknowns[]
#
# --- phase 4: deliberation ---
# Objection: target_domain, target_claim, objection, severity 1-3
# DebateTurn: domain, round_index, agreements[], objections[], tradeoffs[],
#             revised_stance?
# Deliberation: rounds[][], consensus[], unresolved[]
#
# --- phase 5: verdict ---
# Verdict: recommendation, rationale, key_tradeoffs[], conditions[], dissent[],
#          next_steps[], confidence, open_questions[]
#
# --- whole run ---
# CouncilSession: session_id, request, dispatch, briefs[], deliberation, verdict,
#                 started_at, finished_at, usage{}
