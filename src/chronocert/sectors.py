"""Sector profiles: Y_data (data shelf-life) and X (migration time) in years.

Y_data is an *assumption*, not a measurement. It reflects how long data
transmitted over a session must remain confidential against HNDL attacks.
X is an estimate of how long migration to PQC will take for the sector.

Sources:
- Financial: PCI-DSS (1 year), SOX (7 years), GDPR (varies)
- Healthcare: HIPAA (6 years), patient lifetime (25 years)
- Government: state secrets (25 years), IR 8547 (2035 deadline)
- E-commerce: order history (5 years), GDPR
- Infrastructure: SCADA/ICS (15 years), NIST SP 800-82
- Education: student records (10 years), FERPA
"""

from __future__ import annotations

from typing import TypedDict


class SectorProfile(TypedDict):
    """A sector's Y_data (years), X (years), and description."""

    Y_data: float
    X: float
    description: str


SECTORS: dict[str, SectorProfile] = {
    "financial": {
        "Y_data": 10.0,
        "X": 3.0,
        "description": "Banking, payments, insurance",
    },
    "healthcare": {
        "Y_data": 25.0,
        "X": 4.0,
        "description": "Hospitals, EHR, pharma",
    },
    "government": {
        "Y_data": 25.0,
        "X": 5.0,
        "description": "Public sector, defense",
    },
    "ecommerce": {
        "Y_data": 5.0,
        "X": 2.0,
        "description": "Retail, marketplaces",
    },
    "infrastructure": {
        "Y_data": 15.0,
        "X": 6.0,
        "description": "Energy, water, transport (SCADA/ICS)",
    },
    "education": {
        "Y_data": 10.0,
        "X": 2.0,
        "description": "Universities, schools",
    },
    "generic": {
        "Y_data": 5.0,
        "X": 3.0,
        "description": "Unknown sector (default)",
    },
}


def get_sector(name: str) -> SectorProfile:
    """Return the sector profile, or the generic default if unknown.

    >>> get_sector("healthcare")["Y_data"]
    25.0
    >>> get_sector("unknown")["Y_data"]
    5.0
    """
    return SECTORS.get(name, SECTORS["generic"])


def list_sectors() -> list[str]:
    """Return all known sector names (including 'generic')."""
    return list(SECTORS.keys())


def is_known_sector(name: str) -> bool:
    """Return True if the sector is explicitly defined (not generic)."""
    return name in SECTORS and name != "generic"
