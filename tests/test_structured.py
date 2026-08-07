"""Schema contracts that structured output depends on."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from cityhall.schemas import (
    Confidence,
    DebateTurn,
    Domain,
    ExpertBrief,
    Stance,
    Verdict,
)


def test_debate_turn_requires_engagement_fields():
    with pytest.raises(ValidationError):
        DebateTurn(domain=Domain.DEVELOPER)  # type: ignore[call-arg]


def test_debate_turn_round_trip():
    turn = DebateTurn(
        domain=Domain.PUBLIC_WORKS,
        agreements=["(developer-1) Parcel is sewered."],
        objections=[],
        tradeoffs=["More density costs lift-station headroom."],
        round_index=2,
    )
    assert turn.model_dump()["round_index"] == 2


def test_expert_brief_and_verdict_minimal():
    brief = ExpertBrief(
        domain=Domain.ENERGY,
        stance=Stance.NEUTRAL,
        headline="Feeder capacity unknown.",
        findings=[],
        unknowns=["FPL feeder maps are not public."],
    )
    verdict = Verdict(
        recommendation="Do not proceed without a utility study.",
        rationale="Energy seat could not confirm capacity.",
        key_tradeoffs=["Speed now costs outage risk later."],
        confidence=Confidence.LOW,
    )
    assert brief.domain is Domain.ENERGY
    assert verdict.confidence is Confidence.LOW
