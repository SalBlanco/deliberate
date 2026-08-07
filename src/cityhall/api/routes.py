"""HTTP endpoints."""

from __future__ import annotations

import json
import os
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[3]
MAP_DIR = ROOT / "data" / "map"

router = APIRouter(prefix="/api")

LAYER_TITLES = {
    "site": "Subject site",
    "developer": "Zoning & parcels",
    "environmentalist": "Flood & climate",
    "transportation": "Transportation",
    "economist": "Fiscal & assessment",
    "attorney": "Legal process",
    "resident_advocate": "Neighborhood demographics",
    "public_works": "Public works",
    "energy": "Energy & grid",
}

DEFAULT_CENTER = {"lat": 25.8576, "lng": -80.2782}
DEFAULT_ZOOM = 16
DEFAULT_SITE_ID = "downtown_parcel"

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


def _local_git_info() -> dict[str, str | None]:
    def run(args: list[str]) -> str | None:
        try:
            result = subprocess.run(
                args,
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            return result.stdout.strip() or None
        except (OSError, subprocess.CalledProcessError):
            return None

    return {
        "commit_sha": run(["git", "rev-parse", "HEAD"]),
        "branch": run(["git", "rev-parse", "--abbrev-ref", "HEAD"]),
        "commit_message": run(["git", "log", "-1", "--pretty=%s"]),
    }


@router.get("/deploy-info")
async def deploy_info() -> dict:
    git = _local_git_info()
    vercel_git_sha = os.getenv("VERCEL_GIT_COMMIT_SHA")
    from_git = bool(vercel_git_sha)
    commit_sha = vercel_git_sha or git["commit_sha"]
    branch = os.getenv("VERCEL_GIT_COMMIT_REF") or git["branch"]
    return {
        "source": "git" if from_git else "local-upload",
        "auto_deploy": from_git,
        "repo_url": "https://github.com/SalBlanco/deliberate",
        "commit_sha": commit_sha,
        "commit_short": commit_sha[:7] if commit_sha else None,
        "commit_message": os.getenv("VERCEL_GIT_COMMIT_MESSAGE") or git["commit_message"],
        "branch": branch,
        "environment": os.getenv("VERCEL_ENV", "development"),
        "deployment_url": os.getenv("VERCEL_URL"),
        "sync_hint": None
        if from_git
        else "Run `python scripts/deploy_local.py` from your machine to push local files to Vercel.",
    }


@router.get("/health")
async def health() -> dict:
    deploy = await deploy_info()
    return {
        "status": "ok",
        "model_server": False,
        "message": "API is live; deliberation pipeline not yet implemented.",
        "deploy": deploy,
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


@lru_cache(maxsize=1)
def _load_sites() -> list[dict[str, Any]]:
    path = MAP_DIR / "sites.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _load_geojson() -> dict[str, Any]:
    path = MAP_DIR / "hialeah_demo.geojson"
    if not path.exists():
        return {"type": "FeatureCollection", "features": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _site_by_id(site_id: str) -> dict[str, Any] | None:
    for site in _load_sites():
        if site.get("site_id") == site_id:
            return site
    return None


def _resolve_site(
    *,
    site_id: str | None = None,
    question: str | None = None,
    location: str | None = None,
) -> dict[str, Any]:
    sites = _load_sites()
    if not sites:
        return {
            "site_id": DEFAULT_SITE_ID,
            "label": "Downtown Hialeah",
            "address": "Hialeah, FL",
            "lat": DEFAULT_CENTER["lat"],
            "lng": DEFAULT_CENTER["lng"],
            "question_hints": [],
        }

    if site_id:
        match = _site_by_id(site_id)
        if match:
            return match

    haystack = " ".join(filter(None, [question or "", location or ""])).lower()
    if haystack:
        best: dict[str, Any] | None = None
        best_score = 0
        for site in sites:
            score = 0
            for hint in site.get("question_hints") or []:
                if hint.lower() in haystack:
                    score += len(hint)
            label = (site.get("label") or "").lower()
            if label and label in haystack:
                score += len(label)
            if score > best_score:
                best_score = score
                best = site
        if best:
            return best

    default = _site_by_id(DEFAULT_SITE_ID)
    return default or sites[0]


def _layers_for_site(site_id: str) -> list[dict[str, Any]]:
    geojson = _load_geojson()
    features = [
        f
        for f in geojson.get("features") or []
        if (f.get("properties") or {}).get("site_id") == site_id
    ]

    by_domain: dict[str, list[dict[str, Any]]] = {}
    for feature in features:
        props = feature.get("properties") or {}
        domain = props.get("domain") or "site"
        by_domain.setdefault(domain, []).append(feature)

    layers: list[dict[str, Any]] = []
    # site first, then committee order
    domain_order = ["site"] + [m["domain"] for m in COMMITTEE]
    for domain in domain_order:
        feats = by_domain.get(domain)
        if not feats:
            continue
        visible_on = "start" if domain == "site" else (
            feats[0].get("properties", {}).get("visible_on") or "tool"
        )
        layers.append(
            {
                "id": f"{site_id}-{domain}",
                "domain": domain,
                "title": LAYER_TITLES.get(domain, domain.replace("_", " ").title()),
                "visible_on": visible_on,
                "geojson": {"type": "FeatureCollection", "features": feats},
            }
        )
    return layers


def _site_summary(site: dict[str, Any], layers: list[dict[str, Any]]) -> dict[str, Any]:
    zoning = None
    flood = None
    for layer in layers:
        for feat in layer["geojson"]["features"]:
            props = feat.get("properties") or {}
            if zoning is None and props.get("zoning"):
                zoning = props["zoning"]
            if flood is None and props.get("fema_zone"):
                flood = props["fema_zone"]
    return {
        "address": site.get("address"),
        "zoning": zoning,
        "fema_zone": flood,
        "one_liner": (
            f"{site.get('address')} — zoning {zoning or 'n/a'}, "
            f"FEMA {flood or 'n/a'}"
        ),
    }


@router.get("/map/config")
async def map_config() -> dict:
    key = os.getenv("GOOGLE_MAPS_API_KEY") or None
    return {
        "mapsApiKey": key,
        "defaultCenter": DEFAULT_CENTER,
        "defaultZoom": DEFAULT_ZOOM,
        "hasKey": bool(key),
    }


@router.get("/map/geojson")
async def map_geojson() -> dict:
    return _load_geojson()


@router.get("/map/context")
async def map_context(
    question: str | None = Query(None),
    location: str | None = Query(None),
    site_id: str | None = Query(None),
) -> dict:
    if not (MAP_DIR / "sites.json").exists():
        raise HTTPException(status_code=404, detail="Map demo data not found")

    site = _resolve_site(site_id=site_id, question=question, location=location)
    layers = _layers_for_site(site["site_id"])
    return {
        "site": site,
        "summary": _site_summary(site, layers),
        "layers": layers,
        "center": {"lat": site["lat"], "lng": site["lng"]},
        "zoom": DEFAULT_ZOOM,
    }
