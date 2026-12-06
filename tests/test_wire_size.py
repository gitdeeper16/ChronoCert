"""Tests for chronocert.wire_size (10 tests)."""

import pytest

from chronocert.wire_size import (
    IW10_BYTES,
    SIZES,
    cert_size,
    chain_wire_size,
    iw10_breach,
    iw10_breach_current,
    iw10_breach_target,
)


# ═══════════════════════════════════════════════════════════
# SIZES dict (3 tests)
# ═══════════════════════════════════════════════════════════

def test_01_sizes_dict_complete():
    required = {
        "RSA-2048", "RSA-4096",
        "ECDSA-P256", "ECDSA-P384",
        "Ed25519",
        "ML-DSA-44", "ML-DSA-65", "ML-DSA-87",
    }
    assert required.issubset(SIZES.keys())


def test_02_ml_dsa_65_sizes_from_fips_204():
    # FIPS 204: ML-DSA-65 sig = 3309, pubkey = 1952
    s = SIZES["ML-DSA-65"]
    assert s["sig"] == 3309
    assert s["pubkey"] == 1952


def test_03_classical_sizes_from_rfc():
    # RFC 8446 / RFC 8017
    assert SIZES["ECDSA-P256"]["sig"] == 72
    assert SIZES["ECDSA-P256"]["pubkey"] == 64
    assert SIZES["RSA-2048"]["sig"] == 256
    assert SIZES["RSA-2048"]["pubkey"] == 270


# ═══════════════════════════════════════════════════════════
# cert_size (3 tests)
# ═══════════════════════════════════════════════════════════

def test_04_cert_size_ecdsa():
    assert cert_size("ECDSA-P256") == 136  # 72 + 64


def test_05_cert_size_ml_dsa_65():
    assert cert_size("ML-DSA-65") == 5261  # 3309 + 1952


def test_06_cert_size_unknown_raises():
    with pytest.raises(ValueError, match="Unknown algorithm"):
        cert_size("NONEXISTENT-999")


# ═══════════════════════════════════════════════════════════
# chain_wire_size (2 tests)
# ═══════════════════════════════════════════════════════════

def test_07_chain_wire_size_mixed_chain():
    result = chain_wire_size(
        ["ECDSA-P256", "RSA-2048", "RSA-4096"],
        target_alg="ML-DSA-65",
    )
    assert result["cert_count"] == 3
    assert result["current_bytes"] == 1700  # 136 + 526 + 1038
    assert result["target_bytes"] == 15783   # 3 × 5261
    assert result["inflation_bytes"] == 14083
    assert 800 < result["inflation_pct"] < 850  # ~828%


def test_08_chain_wire_size_single_cert():
    result = chain_wire_size(["ECDSA-P256"], target_alg="ML-DSA-65")
    assert result["cert_count"] == 1
    assert result["current_bytes"] == 136
    assert result["target_bytes"] == 5261
    assert result["inflation_bytes"] == 5125


# ═══════════════════════════════════════════════════════════
# iw10_breach_current (2 tests)
# ═══════════════════════════════════════════════════════════

def test_09_iw10_current_classical_safe():
    # ECDSA chain: 3 × 136 = 408 B < 14,480
    assert iw10_breach_current(["ECDSA-P256"] * 3) is False
    # RSA chain: 3 × 526 = 1,578 B < 14,480
    assert iw10_breach_current(["RSA-2048"] * 3) is False
    # RSA-4096 chain: 3 × 1038 = 3,114 B < 14,480
    assert iw10_breach_current(["RSA-4096"] * 3) is False


# ═══════════════════════════════════════════════════════════
# iw10_breach_target (1 test)
# ═══════════════════════════════════════════════════════════

def test_10_iw10_target_ml_dsa_exceeds():
    # ML-DSA-65: 3 × 5261 = 15,783 B > 14,480
    assert iw10_breach_target(["ECDSA-P256"] * 3, target_alg="ML-DSA-65") is True
    # ML-DSA-44: 3 × 3732 = 11,196 B < 14,480
    assert iw10_breach_target(["ECDSA-P256"] * 3, target_alg="ML-DSA-44") is False
    # ML-DSA-87: 3 × 7219 = 21,657 B > 14,480
    assert iw10_breach_target(["ECDSA-P256"] * 3, target_alg="ML-DSA-87") is True


# ═══════════════════════════════════════════════════════════
# iw10_breach (combined, 1 test)
# ═══════════════════════════════════════════════════════════

def test_11_iw10_breach_combined():
    # Current safe, but ML-DSA-65 target exceeds → True
    assert iw10_breach(["ECDSA-P256"] * 3) is True
    # Current safe, ML-DSA-44 target safe → False
    assert iw10_breach(["ECDSA-P256"] * 3, target_alg="ML-DSA-44") is False
    # Current exceeds (large chain) → True regardless
    assert iw10_breach(["RSA-4096"] * 6) is True
