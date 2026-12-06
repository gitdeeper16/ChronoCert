"""Integration tests for ChronoCert end-to-end pipeline (5 tests).

These tests exercise the full pipeline without network access, using
mocked TLS sockets. They verify that scan → chain → classify → rank
works together as a single unit.
"""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from chronocert.chain import analyze_chain, scan_chain
from chronocert.classifier import RiskLevel, classify_chain, rank_chains
from chronocert.cli import main as cli_main
from chronocert.scanner import parse_x509_certificate, scan_host


REF_NOW = datetime(2026, 6, 1, 0, 0, 0, tzinfo=timezone.utc)


def _build_cert(
    cn: str,
    days_valid: int,
    key_type: str = "ecdsa-p256",
    issuer_cn: str | None = None,
    is_ca: bool = False,
    path_length: int | None = None,
) -> x509.Certificate:
    not_before = REF_NOW
    not_after = REF_NOW + timedelta(days=days_valid)

    if key_type == "rsa-2048":
        from cryptography.hazmat.primitives.asymmetric import rsa
        pk = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        h = hashes.SHA256()
    else:
        pk = ec.generate_private_key(ec.SECP256R1())
        h = hashes.SHA256()

    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    issuer_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, issuer_cn or cn)])

    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer_name)
        .public_key(pk.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(not_before)
        .not_valid_after(not_after)
    )
    if is_ca:
        builder = builder.add_extension(
            x509.BasicConstraints(ca=True, path_length=path_length),
            critical=True,
        )
    return builder.sign(pk, h)


def _mock_tls_with_chain(certs: list[x509.Certificate]):
    """Context manager that mocks a TLS connection returning the given chain."""
    ders = [c.public_bytes(serialization.Encoding.DER) for c in certs]

    mock_tls = MagicMock()
    mock_tls.get_verified_chain.return_value = ders
    mock_tls.getpeercert.return_value = ders[0] if ders else None
    mock_tls.__enter__.return_value = mock_tls

    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls

    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    return (
        patch("chronocert.scanner.socket.create_connection", return_value=mock_sock),
        patch("chronocert.scanner.ssl.create_default_context", return_value=mock_ctx),
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    )


# ═══════════════════════════════════════════════════════════
# Integration test 1: full pipeline (scan → chain → classify)
# ═══════════════════════════════════════════════════════════

def test_01_full_pipeline_single_host():
    """Scan, analyze, and classify a single host in one flow."""
    leaf = _build_cert("example.test", 90)
    inter = _build_cert("ca.test", 3650, issuer_cn="ca.test", is_ca=True)

    patches = _mock_tls_with_chain([leaf, inter])
    for p in patches:
        p.start()
    try:
        # 1) scan (leaf)
        info = scan_host("example.test", now=REF_NOW)
        assert info.key_algorithm == "ECDSA-P256"
        assert info.lifetime_days == pytest.approx(90.0, rel=1e-2)

        # 2) chain
        chain = scan_chain("example.test", now=REF_NOW)
        assert chain.chain_length == 2
        assert chain.weakest_link_index == 1  # intermediate is longer-lived

        # 3) classify (healthcare sector, Z=8)
        risk = classify_chain(chain, sector="healthcare", Z=8)
        # T_cert=10 + X=4 = 14 > 8 → identity-exposed
        # Y_data=25 + X=4 = 29 > 8 → hndl-exposed
        # max_lifetime=10 > 5 → urgent
        assert risk.risk == RiskLevel.URGENT
        assert risk.mosca.overall_label == "both"
    finally:
        for p in patches:
            p.stop()


# ═══════════════════════════════════════════════════════════
# Integration test 2: rank_chains across sectors
# ═══════════════════════════════════════════════════════════

def test_02_rank_chains_across_sectors():
    """Build chains for different sectors, rank by urgency."""
    short_chain = analyze_chain(
        [_build_cert("short.test", 90)],
        hostname="short.test",
        now=REF_NOW,
    )
    long_chain = analyze_chain(
        [_build_cert("long.test", 3650)],
        hostname="long.test",
        now=REF_NOW,
    )

    risks = [
        classify_chain(short_chain, sector="ecommerce", Z=8),   # safe
        classify_chain(long_chain, sector="healthcare", Z=8),   # urgent
        classify_chain(short_chain, sector="financial", Z=8),   # hndl-only
    ]
    ranked = rank_chains(risks)

    assert ranked[0].risk == RiskLevel.URGENT
    assert ranked[-1].risk == RiskLevel.SAFE
    assert len(ranked) == 3


# ═══════════════════════════════════════════════════════════
# Integration test 3: CLI info (no network)
# ═══════════════════════════════════════════════════════════

def test_03_cli_info(capsys):
    """CLI `info` prints version and DOI."""
    rc = cli_main(["info"])
    captured = capsys.readouterr()
    assert rc == 0
    assert "chronocert 0.1.0" in captured.out
    assert "10.5281/zenodo.24852108" in captured.out


# ═══════════════════════════════════════════════════════════
# Integration test 4: CLI scan (mocked)
# ═══════════════════════════════════════════════════════════

def test_04_cli_scan_mocked(capsys):
    """CLI `scan` prints JSON for a mocked host."""
    leaf = _build_cert("mocked.test", 90)

    # Mock only scanner.fetch_leaf_certificate
    with patch("chronocert.scanner.fetch_leaf_certificate", return_value=leaf):
        rc = cli_main(["scan", "mocked.test"])
    captured = capsys.readouterr()
    assert rc == 0
    assert "mocked.test" in captured.out
    assert "ECDSA-P256" in captured.out


# ═══════════════════════════════════════════════════════════
# Integration test 5: JSON round-trip (to_dict → JSON)
# ═══════════════════════════════════════════════════════════

def test_05_json_roundtrip():
    """ChainInfo + ChainRisk serialize to JSON-compatible dicts."""
    import json

    leaf = _build_cert("json.test", 90)
    inter = _build_cert("ca.test", 3650, issuer_cn="ca.test", is_ca=True)
    chain = analyze_chain([leaf, inter], hostname="json.test", now=REF_NOW)
    risk = classify_chain(chain, sector="financial", Z=8)

    # Should not raise
    json_str = json.dumps(
        {"chain": chain.to_dict(), "risk": risk.to_dict()},
        indent=2,
        ensure_ascii=False,
    )

    # Round-trip
    parsed = json.loads(json_str)
    assert parsed["chain"]["chain_length"] == 2
    assert parsed["risk"]["sector"] == "financial"
    assert parsed["risk"]["risk"] in (
        "safe", "identity-only", "hndl-only", "both", "urgent"
    )
