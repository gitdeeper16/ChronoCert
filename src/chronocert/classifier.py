"""Risk classifier: combine chain analysis + Mosca into a single label."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from chronocert.chain import ChainInfo
from chronocert.mosca import MoscaResult, mosca_margin
from chronocert.sectors import SectorProfile, get_sector


class RiskLevel(str, Enum):
    """Five-level risk scale."""

    SAFE = "safe"
    IDENTITY_ONLY = "identity-only"
    HNDL_ONLY = "hndl-only"
    BOTH = "both"
    URGENT = "urgent"


@dataclass(frozen=True)
class ChainRisk:
    """Combined risk assessment for a chain."""

    hostname: str
    sector: str
    T_cert: float
    Y_data: float
    X: float
    Z: float
    mosca: MoscaResult
    risk: RiskLevel
    rank: int
    recommendation: str

    def to_dict(self) -> dict:
        return {
            "hostname": self.hostname,
            "sector": self.sector,
            "T_cert": self.T_cert,
            "Y_data": self.Y_data,
            "X": self.X,
            "Z": self.Z,
            "mosca": self.mosca.to_dict(),
            "risk": self.risk.value,
            "rank": self.rank,
            "recommendation": self.recommendation,
        }


# Rank: lower = more urgent
_RANK = {
    RiskLevel.URGENT: 1,
    RiskLevel.BOTH: 2,
    RiskLevel.HNDL_ONLY: 3,
    RiskLevel.IDENTITY_ONLY: 4,
    RiskLevel.SAFE: 5,
}

_RECOMMENDATION = {
    RiskLevel.SAFE: "No action; re-check annually.",
    RiskLevel.IDENTITY_ONLY: "Re-issue with shorter lifetime; migrate leaf signatures.",
    RiskLevel.HNDL_ONLY: "Migrate key exchange to hybrid (X25519MLKEM768) now.",
    RiskLevel.BOTH: "Urgent: migrate both key exchange and signatures.",
    RiskLevel.URGENT: "Immediate: rotate keys, shorten lifetime, migrate to PQC.",
}


def _risk_from_mosca(result: MoscaResult, max_lifetime: float) -> RiskLevel:
    """Map Mosca flags + weakest-link lifetime to a RiskLevel."""
    if result.overall_label == "safe":
        return RiskLevel.SAFE
    if result.overall_label == "identity-only":
        return RiskLevel.IDENTITY_ONLY
    if result.overall_label == "hndl-only":
        return RiskLevel.HNDL_ONLY
    # both
    if max_lifetime > 5.0:
        return RiskLevel.URGENT
    return RiskLevel.BOTH


def classify_chain(
    chain: ChainInfo,
    sector: str | SectorProfile = "generic",
    Z: float = 8.0,
) -> ChainRisk:
    """Classify a chain's quantum risk.

    Parameters
    ----------
    chain : ChainInfo
        Full chain analysis (from chain.analyze_chain).
    sector : str | SectorProfile
        Sector name (financial, healthcare, ...) or explicit profile.
    Z : float
        CRQC horizon in years (default 8).
    """
    if isinstance(sector, str):
        profile = get_sector(sector)
        sector_name = sector
    else:
        profile = sector
        sector_name = "custom"

    T_cert = chain.max_lifetime_years
    Y_data = profile["Y_data"]
    X = profile["X"]

    result = mosca_margin(T_cert=T_cert, Y_data=Y_data, X=X, Z=Z)
    risk = _risk_from_mosca(result, max_lifetime=T_cert)

    return ChainRisk(
        hostname=chain.hostname,
        sector=sector_name,
        T_cert=T_cert,
        Y_data=Y_data,
        X=X,
        Z=Z,
        mosca=result,
        risk=risk,
        rank=_RANK[risk],
        recommendation=_RECOMMENDATION[risk],
    )


def rank_chains(risks: list[ChainRisk]) -> list[ChainRisk]:
    """Sort chains by urgency (most urgent first)."""
    return sorted(risks, key=lambda r: (r.rank, r.mosca.hndl_margin))
