"""Committee roster integrity."""

from __future__ import annotations

from cityhall.council.roster import ROSTER, mandate_table
from cityhall.research.sources import allowed_domains
from cityhall.schemas import Domain


def test_every_domain_has_a_spec_and_sources():
    for domain in Domain:
        assert domain in ROSTER
        spec = ROSTER[domain]
        assert spec.title
        assert spec.mandate
        assert spec.focus
        assert spec.lens
        assert allowed_domains(domain), f"{domain} has an empty allowlist"


def test_mandate_table_lists_every_seat():
    table = mandate_table()
    for domain in Domain:
        assert domain.value in table
