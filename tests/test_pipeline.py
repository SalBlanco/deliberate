"""Graph routing: fan-out decisions without calling a model."""

from __future__ import annotations

from unittest.mock import patch

from cityhall.council.roster import ROSTER
from cityhall.graph.build import _fan_out_debate, _fan_out_experts
from cityhall.schemas import (
    Dispatch,
    Domain,
    ExpertBrief,
    Stance,
    Task,
)


def _brief(domain: Domain) -> ExpertBrief:
    return ExpertBrief(
        domain=domain,
        stance=Stance.NEUTRAL,
        headline=f"{domain.value} headline",
        findings=[],
    )


def test_roster_has_eight_seats():
    assert set(ROSTER) == set(Domain)
    assert len(ROSTER) == 8


def test_empty_dispatch_skips_experts():
    state = {
        "question": "Anything?",
        "dispatch": Dispatch(
            interpretation="unclear",
            decision_type="unknown",
            tasks=[],
        ),
    }
    assert _fan_out_experts(state) == "verdict"


def test_dispatch_fans_out_one_send_per_task():
    tasks = [
        Task(domain=Domain.DEVELOPER, question="Zoning?", rationale="land use"),
        Task(domain=Domain.ATTORNEY, question="Legal?", rationale="code"),
    ]
    state = {
        "question": "Build what?",
        "location": None,
        "dispatch": Dispatch(
            interpretation="land use",
            decision_type="land use",
            tasks=tasks,
        ),
    }
    sends = _fan_out_experts(state)
    assert isinstance(sends, list)
    assert len(sends) == 2
    assert {s.node for s in sends} == {"expert"}


def test_debate_skipped_when_rounds_zero():
    state = {
        "question": "q",
        "briefs": [_brief(Domain.DEVELOPER), _brief(Domain.ATTORNEY)],
        "debate_round": 0,
    }
    with patch("cityhall.graph.build.get_settings") as gs:
        gs.return_value.debate_rounds = 0
        assert _fan_out_debate(state) == "verdict"


def test_debate_skipped_with_single_brief():
    state = {
        "question": "q",
        "briefs": [_brief(Domain.DEVELOPER)],
        "debate_round": 0,
    }
    with patch("cityhall.graph.build.get_settings") as gs:
        gs.return_value.debate_rounds = 1
        assert _fan_out_debate(state) == "verdict"


def test_debate_fans_out_and_stops_after_configured_rounds():
    briefs = [_brief(Domain.DEVELOPER), _brief(Domain.ENVIRONMENTALIST)]
    with patch("cityhall.graph.build.get_settings") as gs:
        gs.return_value.debate_rounds = 2

        round1 = _fan_out_debate(
            {"question": "q", "briefs": briefs, "debate_round": 0, "debate": []}
        )
        assert isinstance(round1, list)
        assert len(round1) == 2
        assert all(s.node == "debate" for s in round1)
        assert {s.arg["round_index"] for s in round1} == {1}

        round2 = _fan_out_debate(
            {"question": "q", "briefs": briefs, "debate_round": 1, "debate": []}
        )
        assert isinstance(round2, list)
        assert {s.arg["round_index"] for s in round2} == {2}

        done = _fan_out_debate(
            {"question": "q", "briefs": briefs, "debate_round": 2, "debate": []}
        )
        assert done == "verdict"
