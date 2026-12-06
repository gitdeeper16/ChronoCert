"""Tests for chronocert.classifier (10 tests)."""

from datetime import datetime, timedelta, timezone

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from chronocert.chain import analyze_chain
from chronocert.classifier import (
    ChainRisk,
    RiskLevel,
    classify_chain,
    rank_chains,
)


REF_NOW = datetime(2026, 6, 1, 0, 0, 0, tzinfo=timezone.utc)


def _build_cert(cn: str, days_valid: int, is_ca: bool = False) -> x509.Certificate:
    not_before = REF_NOW
    not_after = REF_NOW + timedelta(days=days_valid)
    pk = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(pk.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(not_before)
        .not_valid_after(not_after)
    )
    if is_ca:
        builder = builder.add_extension(
            x509.BasicConstraints(ca=True, path_length=None), critical=True
        )
    return builder.sign(pk, hashes.SHA256())


def _build_chain(max_lifetime_days: int):
    """Build a single-cert chain with given lifetime."""
    cert = _build_cert("test.test", days_valid=max_lifetime_days)
    return analyze_chain([cert], hostname="test.test", now=REF_NOW)


# ═══════════════════════════════════════════════════════════
# RiskLevel enum (2 tests)
# ═══════════════════════════════════════════════════════════

def test_01_risk_level_values():
    assert RiskLevel.SAFE.value == "safe"
    assert RiskLevel.IDENTITY_ONLY.value == "identity-only"
    assert RiskLevel.HNDL_ONLY.value == "hndl-only"
    assert RiskLevel.BOTH.value == "both"
    assert RiskLevel.URGENT.value == "urgent"


def test_02_risk_level_is_str_enum():
    # Should be usable as string
    assert isinstance(RiskLevel.SAFE, str)
    assert RiskLevel.SAFE == "safe"


# ═══════════════════════════════════════════════════════════
# classify_chain (5 tests)
# ═══════════════════════════════════════════════════════════

def test_03_classify_safe():
    # Leaf 90 days, e-commerce (Y=5, X=2), Z=10
    chain = _build_chain(90)
    risk = classify_chain(chain, sector="ecommerce", Z=10)
    assert isinstance(risk, ChainRisk)
    assert risk.risk == RiskLevel.SAFE
    assert risk.rank == 5


def test_04_classify_hndl_only():
    # Leaf 90 days, healthcare (Y=25, X=4), Z=8
    chain = _build_chain(90)
    risk = classify_chain(chain, sector="healthcare", Z=8)
    assert risk.risk == RiskLevel.HNDL_ONLY
    assert risk.rank == 3
    assert "hndl" in risk.recommendation.lower() or "key exchange" in risk.recommendation.lower()


def test_05_classify_identity_only():
    # Leaf 10 years, e-commerce (Y=5, X=2), Z=8
    chain = _build_chain(3650)
    risk = classify_chain(chain, sector="ecommerce", Z=8)
    assert risk.risk == RiskLevel.IDENTITY_ONLY


def test_06_classify_both_short():
    # Leaf 5 years, healthcare (Y=25, X=4), Z=8
    chain = _build_chain(1825)
    risk = classify_chain(chain, sector="healthcare", Z=8)
    # T_cert=5 + X=4 = 9 > 8 (identity exposed)
    # Y_data=25 + X=4 = 29 > 8 (HNDL exposed)
    # max_lifetime = 5 (not > 5) → BOTH
    assert risk.risk in (RiskLevel.BOTH, RiskLevel.URGENT)


def test_07_classify_urgent_long_lifetime():
    # Leaf 10 years, healthcare (Y=25, X=4), Z=8
    chain = _build_chain(3650)
    risk = classify_chain(chain, sector="healthcare", Z=8)
    # max_lifetime = 10 > 5 → URGENT
    assert risk.risk == RiskLevel.URGENT


# ═══════════════════════════════════════════════════════════
# ChainRisk fields (1 test)
# ═══════════════════════════════════════════════════════════

def test_08_chain_risk_fields_and_to_dict():
    chain = _build_chain(90)
    risk = classify_chain(chain, sector="financial", Z=8)
    assert risk.hostname == "test.test"
    assert risk.sector == "financial"
    assert risk.T_cert > 0
    assert risk.Y_data == 10.0
    assert risk.X == 3.0
    assert risk.Z == 8.0
    d = risk.to_dict()
    assert set(d.keys()) == {
        "hostname", "sector", "T_cert", "Y_data", "X", "Z",
        "mosca", "risk", "rank", "recommendation",
    }
    assert isinstance(d["mosca"], dict)


# ═══════════════════════════════════════════════════════════
# rank_chains (2 tests)
# ═══════════════════════════════════════════════════════════

def test_09_rank_chains_order():
    # Build chains with different sectors
    chains = [
        (_build_chain(90), "ecommerce"),       # safe
        (_build_chain(3650), "healthcare"),   # urgent
        (_build_chain(90), "financial"),       # hndl-only
    ]
    risks = [classify_chain(c, sector=s, Z=8) for c, s in chains]
    ranked = rank_chains(risks)
    # Urgent first (rank 1), then HNDL (3), then safe (5)
    assert ranked[0].risk == RiskLevel.URGENT
    assert ranked[-1].risk == RiskLevel.SAFE


def test_10_rank_chains_empty():
    assert rank_chains([]) == []
