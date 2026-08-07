"""Graph state.

`briefs` and `debate` use `operator.add` reducers because eight expert nodes
write to them concurrently — without a reducer LangGraph rejects the parallel
writes as a conflict.
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from cityhall.schemas import DebateTurn, Dispatch, ExpertBrief, Task, Verdict


class CouncilState(TypedDict, total=False):
    """Top-level state threaded through the whole run."""

    question: str
    location: str | None
    dispatch: Dispatch
    briefs: Annotated[list[ExpertBrief], operator.add]
    debate: Annotated[list[DebateTurn], operator.add]
    #: How many deliberation rounds have already finished. Fan-out compares
    #: this to `settings.debate_rounds` before spawning another round.
    debate_round: int
    verdict: Verdict


class ExpertTaskState(TypedDict):
    """What one expert node receives via Send()."""

    question: str
    location: str | None
    task: Task


class DebateTaskState(TypedDict):
    """What one debate node receives via Send()."""

    question: str
    own_brief: ExpertBrief
    other_briefs: list[ExpertBrief]
    prior_turns: list[DebateTurn]
    round_index: int
