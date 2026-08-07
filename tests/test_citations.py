"""Citation enforcement and empty-committee verdict."""

from __future__ import annotations

from cityhall.graph.nodes import _empty_committee_verdict, _enforce_citations
from cityhall.research.sources import normalize_url
from cityhall.schemas import (
    Citation,
    Confidence,
    Domain,
    ExpertBrief,
    Finding,
    Stance,
)


def test_enforce_citations_drops_fabricated_url():
    brief = ExpertBrief(
        domain=Domain.ECONOMIST,
        stance=Stance.SUPPORT,
        headline="Tax yield rises.",
        findings=[
            Finding(
                claim="Millage is 6.3 mills.",
                confidence=Confidence.HIGH,
                citations=[
                    Citation(title="real", url="https://www.hialeahfl.gov/budget"),
                    Citation(title="fake", url="https://totally-made-up.example/budget"),
                ],
            )
        ],
    )
    retrieved = {normalize_url("https://hialeahfl.gov/budget")}
    _enforce_citations(brief, retrieved)

    assert len(brief.findings) == 1
    assert len(brief.findings[0].citations) == 1
    assert "hialeahfl.gov" in brief.findings[0].citations[0].url


def test_enforce_citations_moves_unsourced_finding_to_unknowns():
    brief = ExpertBrief(
        domain=Domain.DEVELOPER,
        stance=Stance.NEUTRAL,
        headline="Zoning unclear.",
        findings=[
            Finding(
                claim="Parcel is R-1.",
                confidence=Confidence.MEDIUM,
                citations=[Citation(title="invented", url="https://fake.example/z")],
            )
        ],
        unknowns=[],
    )
    _enforce_citations(brief, retrieved=set())

    assert brief.findings == []
    assert any("Could not source" in u for u in brief.unknowns)


def test_empty_committee_verdict_is_low_confidence():
    v = _empty_committee_verdict("Where does it flood?")
    assert v.confidence.value == "low"
    assert "could not examine" in v.recommendation.lower()
    assert "Where does it flood?" in v.open_questions
