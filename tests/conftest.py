"""Shared fixtures."""

from __future__ import annotations

import pytest

from cityhall.config import get_settings
from cityhall.schemas import (
    Citation,
    Confidence,
    Domain,
    ExpertBrief,
    Finding,
    Stance,
)


@pytest.fixture(autouse=True)
def _clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def sample_brief() -> ExpertBrief:
    return ExpertBrief(
        domain=Domain.ENVIRONMENTALIST,
        stance=Stance.OPPOSE_UNLESS_MITIGATED,
        headline="Most of Hialeah sits in FEMA flood zone AE.",
        findings=[
            Finding(
                claim="Hialeah is predominantly FEMA Zone AE.",
                confidence=Confidence.HIGH,
                citations=[
                    Citation(
                        title="FEMA MSC",
                        url="https://msc.fema.gov/portal/home",
                    )
                ],
            )
        ],
        risks=["Finished-floor elevations below BFE flood repeatedly."],
        unknowns=[],
    )
