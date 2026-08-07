"""HTTP endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api")

COMMITTEE = [
    {
        "domain": "developer",
        "title": "Director of Development Services",
        "mandate": "Can this be built here, under what entitlements, at what scale?",
    },
    {
        "domain": "transportation",
        "title": "Transportation Planning Manager",
        "mandate": "How do people get to and through here, and what breaks if volume changes?",
    },
    {
        "domain": "environmentalist",
        "title": "Environmental Resilience Officer",
        "mandate": "What does the land and the climate do to this, over 30 years?",
    },
    {
        "domain": "economist",
        "title": "Chief Financial Analyst",
        "mandate": "What does this cost, what does it return, and who pays?",
    },
    {
        "domain": "attorney",
        "title": "City Attorney",
        "mandate": "Is this legal, what process does it require, and what gets us sued?",
    },
    {
        "domain": "resident_advocate",
        "title": "Neighborhood Services Advocate",
        "mandate": "Who lives here now, what happens to them, and who was never asked?",
    },
    {
        "domain": "public_works",
        "title": "Public Works Director",
        "mandate": "Can the pipes, plants, and trucks absorb this? What breaks first?",
    },
    {
        "domain": "energy",
        "title": "Energy and Utilities Coordinator",
        "mandate": "Can the grid serve this, at what upgrade cost, and does it stay up in a storm?",
    },
]


class CitizenRequest(BaseModel):
    question: str
    location: str | None = None
    jurisdiction: str | None = None


@router.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "model_server": False,
        "message": "API is live; deliberation pipeline not yet implemented.",
    }


@router.get("/committee")
async def committee() -> list[dict]:
    return COMMITTEE


@router.post("/deliberate")
async def deliberate(_request: CitizenRequest) -> dict:
    return {
        "status": "not_implemented",
        "message": "Blocking deliberation endpoint is scaffolded; use /api/deliberate/stream when ready.",
    }


@router.post("/deliberate/stream")
async def deliberate_stream(_request: CitizenRequest) -> dict:
    return {
        "status": "not_implemented",
        "message": "SSE deliberation stream is scaffolded; pipeline wiring is TODO.",
    }
