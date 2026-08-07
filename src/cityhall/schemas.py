"""Objects that cross a phase boundary.

These double as JSON schemas for Ollama's structured-output mode, so every
`description` is prompt text the model actually reads. Keep them terse and
imperative — Gemma follows short field descriptions well and pads long ones.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class Domain(StrEnum):
    DEVELOPER = "developer"
    TRANSPORTATION = "transportation"
    ENVIRONMENTALIST = "environmentalist"
    ECONOMIST = "economist"
    ATTORNEY = "attorney"
    RESIDENT_ADVOCATE = "resident_advocate"
    PUBLIC_WORKS = "public_works"
    ENERGY = "energy"


class Stance(StrEnum):
    SUPPORT = "support"
    SUPPORT_WITH_CONDITIONS = "support_with_conditions"
    NEUTRAL = "neutral"
    OPPOSE_UNLESS_MITIGATED = "oppose_unless_mitigated"
    OPPOSE = "oppose"


class Confidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# --- dispatch -------------------------------------------------------------


class Task(BaseModel):
    domain: Domain = Field(description="Which expert this task is for.")
    question: str = Field(
        description="The specific question this expert must answer, answerable "
        "from their domain alone."
    )
    rationale: str = Field(description="Why this domain is relevant.")


class Dispatch(BaseModel):
    interpretation: str = Field(description="What the citizen is really asking.")
    decision_type: str = Field(
        description="Kind of decision, e.g. 'land use', 'capital prioritization', "
        "'operations tuning', 'risk assessment'."
    )
    tasks: list[Task] = Field(description="One task per relevant expert.")


# --- research -------------------------------------------------------------


class Citation(BaseModel):
    title: str = Field(description="Page or document title.")
    url: str = Field(description="Source URL you actually retrieved.")


class Finding(BaseModel):
    claim: str = Field(description="One checkable statement.")
    confidence: Confidence
    citations: list[Citation] = Field(
        default_factory=list, description="Sources supporting this exact claim."
    )


class ExpertBrief(BaseModel):
    domain: Domain
    stance: Stance
    headline: str = Field(description="The one thing the Mayor must know. One sentence.")
    findings: list[Finding] = Field(description="Evidence supporting your stance.")
    risks: list[str] = Field(default_factory=list, description="What goes wrong.")
    conditions: list[str] = Field(
        default_factory=list, description="Mitigations that would move you to support."
    )
    unknowns: list[str] = Field(
        default_factory=list,
        description="What you could not determine from available sources.",
    )


# --- deliberation ---------------------------------------------------------


class Objection(BaseModel):
    target_domain: Domain = Field(description="Whose claim you are challenging.")
    target_claim: str = Field(description="The claim, quoted or closely paraphrased.")
    objection: str = Field(description="Why it is wrong, incomplete, or in tension.")


class DebateTurn(BaseModel):
    """One member's response to the others.

    `agreements`, `objections`, and `tradeoffs` are deliberately REQUIRED with no
    defaults. When they had defaults, small models satisfied the schema by
    returning `{}` and every round came back empty — silence that looked like
    consensus. Forcing the fields makes the model actually engage.

    `domain` has no default either — the graph stamps the seat identity after
    the model returns, so a missing/mislabelled domain cannot silently become
    "developer".
    """

    domain: Domain = Field(description="Which seat is speaking.")
    agreements: list[str] = Field(
        description="Numbered claims from other members that your own evidence "
        "supports. Quote the claim. Empty only if genuinely nothing overlaps."
    )
    objections: list[Objection] = Field(
        description="Numbered claims your evidence contradicts, or that omit "
        "something your field knows. This is the point of the meeting."
    )
    tradeoffs: list[str] = Field(
        description="Real tensions between what your field measures and what "
        "another field measures. Phrase as 'more X costs Y'."
    )
    revised_stance: Stance | None = Field(
        default=None, description="Only if another member's evidence moved you."
    )
    round_index: int = Field(
        default=1, description="Which deliberation round this turn belongs to."
    )


# --- verdict --------------------------------------------------------------


class Verdict(BaseModel):
    recommendation: str = Field(description="The answer, stated plainly and first.")
    rationale: str = Field(description="Why, in terms a resident can follow.")
    key_tradeoffs: list[str] = Field(description="What is being given up.")
    conditions: list[str] = Field(
        default_factory=list, description="What must be true for this to work."
    )
    dissent: list[str] = Field(
        default_factory=list,
        description="Expert positions you overrode, each naming its domain.",
    )
    next_steps: list[str] = Field(default_factory=list)
    confidence: Confidence
    open_questions: list[str] = Field(default_factory=list)
