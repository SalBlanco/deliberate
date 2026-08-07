"""Graph wiring.

    START → dispatch ─┬─Send→ expert ×N ─→ assemble ─┬─Send→ debate ×N ─→ tally ─┐
                      │                              │                           │
                      └──────────── (no tasks) ──────┴──── (rounds done / <2) ───┼→ verdict → END
                                                                                 │
                                              ◄──── more rounds ─────────────────┘

The two fan-outs use LangGraph's Send API, which is what lets one dispatch node
spawn a variable number of expert nodes decided at runtime. Their writes land in
`briefs` / `debate`, which carry `operator.add` reducers so concurrent writes
merge instead of colliding.

`debate_rounds` is the number of full cross-examination passes. 0 skips
deliberation entirely; each completed pass increments `debate_round` via
`tally_debate` before the next fan-out decision.
"""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

try:  # location moved across LangGraph versions
    from langgraph.types import Send
except ImportError:  # pragma: no cover
    from langgraph.constants import Send  # type: ignore[no-redef]

from cityhall.config import get_settings
from cityhall.graph.nodes import (
    debate_node,
    dispatch_node,
    expert_node,
    tally_debate_node,
    verdict_node,
)
from cityhall.graph.state import CouncilState


def _fan_out_experts(state: CouncilState):
    """One Send per convened seat. They run concurrently."""
    dispatch = state.get("dispatch")
    if not dispatch or not dispatch.tasks:
        return "verdict"
    return [
        Send(
            "expert",
            {
                "question": state["question"],
                "location": state.get("location"),
                "task": task,
            },
        )
        for task in dispatch.tasks
    ]


def _fan_out_debate(state: CouncilState):
    """Each expert reads every other brief (and prior turns, on later rounds)."""
    briefs = state.get("briefs", [])
    rounds = get_settings().debate_rounds
    completed = state.get("debate_round", 0)
    if completed >= rounds or len(briefs) < 2:
        return "verdict"

    prior = state.get("debate", [])
    round_index = completed + 1
    return [
        Send(
            "debate",
            {
                "question": state["question"],
                "own_brief": brief,
                "other_briefs": [b for b in briefs if b.domain != brief.domain],
                "prior_turns": [t for t in prior if t.domain != brief.domain],
                "round_index": round_index,
            },
        )
        for brief in briefs
    ]


def _assemble(state: CouncilState) -> dict:
    """Fan-in barrier. Runs once, after every expert has filed."""
    return {}


def build_graph():
    builder = StateGraph(CouncilState)

    builder.add_node("dispatch", dispatch_node)
    builder.add_node("expert", expert_node)
    builder.add_node("assemble", _assemble)
    builder.add_node("debate", debate_node)
    builder.add_node("tally_debate", tally_debate_node)
    builder.add_node("verdict", verdict_node)

    builder.add_edge(START, "dispatch")
    builder.add_conditional_edges("dispatch", _fan_out_experts, ["expert", "verdict"])
    builder.add_edge("expert", "assemble")
    builder.add_conditional_edges("assemble", _fan_out_debate, ["debate", "verdict"])
    builder.add_edge("debate", "tally_debate")
    builder.add_conditional_edges("tally_debate", _fan_out_debate, ["debate", "verdict"])
    builder.add_edge("verdict", END)

    return builder.compile()
