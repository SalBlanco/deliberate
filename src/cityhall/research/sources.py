"""Which corners of the web each committee member is allowed to search.

Scoping matters more than it looks. Unscoped search is where a municipal expert
picks up a planning blog about Austin and reports it as a Hialeah fact. Every
domain below is either a government publisher of record for Hialeah / Miami-Dade,
or a federal dataset that covers this jurisdiction.

The allowlist is also what makes the eight briefs genuinely independent — if all
experts search the same places they converge on the same evidence and the
deliberation has nothing to work with.
"""

from __future__ import annotations

from urllib.parse import urlparse

from cityhall.schemas import Domain

#: Available to every seat — the primary local publishers of record.
COMMON: tuple[str, ...] = (
    "hialeahfl.gov",
    "miamidade.gov",
    "library.municode.com",  # Hialeah Code of Ordinances
)

#: Domain-specific sources, searched alongside COMMON.
BY_DOMAIN: dict[Domain, tuple[str, ...]] = {
    Domain.DEVELOPER: (
        "gis-mdc.opendata.arcgis.com",  # Miami-Dade parcels, zoning, land use
        "miamidade.gov",
        "hialeahfl.gov",
    ),
    Domain.TRANSPORTATION: (
        "miamidadetpo.org",  # Metropolitan Planning Organization
        "fdot.gov",
        "fl511.com",
        "miamidade.gov",  # DTPW / Metrorail / Metrobus
    ),
    Domain.ENVIRONMENTALIST: (
        "msc.fema.gov",  # Flood Insurance Rate Maps
        "fema.gov",
        "noaa.gov",
        "coast.noaa.gov",  # sea level rise viewer
        "epa.gov",
        "usgs.gov",
        "sfwmd.gov",  # South Florida Water Management District
    ),
    Domain.ECONOMIST: (
        "census.gov",
        "bls.gov",
        "floridarevenue.com",
        "miamidade.gov",  # property appraiser, budget
        "hialeahfl.gov",  # adopted budget, CAFR
    ),
    Domain.ATTORNEY: (
        "library.municode.com",
        "leg.state.fl.us",  # Florida Statutes
        "flsenate.gov",
        "flrules.org",
        "miamidade.gov",
    ),
    Domain.RESIDENT_ADVOCATE: (
        "data.census.gov",
        "census.gov",
        "huduser.gov",
        "hud.gov",
        "miamidade.gov",
        "hialeahhousing.org",  # Hialeah Housing Authority
    ),
    Domain.PUBLIC_WORKS: (
        "miamidade.gov",  # Water & Sewer Department
        "floridadep.gov",
        "sfwmd.gov",
        "hialeahfl.gov",
    ),
    Domain.ENERGY: (
        "fpl.com",  # Florida Power & Light — the serving utility
        "floridapsc.gov",
        "eia.gov",
        "nrel.gov",
    ),
}


def allowed_domains(domain: Domain) -> list[str]:
    """Ordered, de-duplicated allowlist for one committee seat."""
    seen: dict[str, None] = {}
    for d in (*BY_DOMAIN.get(domain, ()), *COMMON):
        seen.setdefault(d, None)
    return list(seen)


def normalize_url(url: str) -> str:
    """Canonical form for citation matching: strip noise, www, trailing slash."""
    cleaned = url.strip().rstrip(".,;)>\"'").rstrip("/")
    try:
        parts = urlparse(cleaned)
    except ValueError:
        return cleaned.lower()
    host = (parts.hostname or "").lower().removeprefix("www.")
    path = parts.path or ""
    query = f"?{parts.query}" if parts.query else ""
    if not host:
        return cleaned.lower()
    return f"{parts.scheme or 'https'}://{host}{path}{query}".lower()


def host_of(url: str) -> str | None:
    try:
        host = urlparse(url.strip()).hostname
    except ValueError:
        return None
    if not host:
        return None
    return host.lower().removeprefix("www.")


def host_allowed(url: str, allowlist: list[str] | tuple[str, ...]) -> bool:
    """True if the URL's host is exactly an allowlisted domain or a subdomain."""
    host = host_of(url)
    if not host:
        return False
    for allowed in allowlist:
        a = allowed.lower().removeprefix("www.")
        if host == a or host.endswith("." + a):
            return True
    return False
