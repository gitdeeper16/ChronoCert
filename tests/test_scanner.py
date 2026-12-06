"""Tests for chronocert.scanner (20 tests)."""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
from cryptography.x509.oid import NameOID

from chronocert.scanner import (
    CertificateInfo,
    extract_san_dns_names,
    normalize_public_key,
    parse_x509_certificate,
    scan_host,
)


REF_NOW = datetime(2026, 6, 1, 0, 0, 0, tzinfo=timezone.utc)


def _build_self_signed_cert(
    common_name: str = "example.com",
    days_valid: int = 90,
    offset_days: int = -10,
    key_type: str = "ecdsa-p256",
    san_domains: list[str] | None = None,
) -> x509.Certificate:
    not_before = REF_NOW + timedelta(days=offset_days)
    not_after = not_before + timedelta(days=days_valid)

    if key_type == "rsa-2048":
        pk = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        h = hashes.SHA256()
    elif key_type == "rsa-4096":
        pk = rsa.generate_private_key(public_exponent=65537, key_size=4096)
        h = hashes.SHA384()
    elif key_type == "ecdsa-p384":
        pk = ec.generate_private_key(ec.SECP384R1())
        h = hashes.SHA384()
    elif key_type == "ed25519":
        pk = ed25519.Ed25519PrivateKey.generate()
        h = None
    else:
        pk = ec.generate_private_key(ec.SECP256R1())
        h = hashes.SHA256()

    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, common_name)])
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(pk.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(not_before)
        .not_valid_after(not_after)
    )
    if san_domains:
        san = x509.SubjectAlternativeName([x509.DNSName(d) for d in san_domains])
        builder = builder.add_extension(san, critical=False)
    return builder.sign(pk, h)


# ═══════════════════════════════════════════════════════════
# normalize_public_key (5 tests)
# ═══════════════════════════════════════════════════════════

def test_01_normalize_rsa_2048():
    pk = rsa.generate_private_key(public_exponent=65537, key_size=2048).public_key()
    assert normalize_public_key(pk) == ("RSA-2048", 2048)


def test_02_normalize_ecdsa_p256():
    pk = ec.generate_private_key(ec.SECP256R1()).public_key()
    assert normalize_public_key(pk) == ("ECDSA-P256", 256)


def test_03_normalize_ecdsa_p384():
    pk = ec.generate_private_key(ec.SECP384R1()).public_key()
    assert normalize_public_key(pk) == ("ECDSA-P384", 384)


def test_04_normalize_ed25519():
    pk = ed25519.Ed25519PrivateKey.generate().public_key()
    assert normalize_public_key(pk) == ("Ed25519", 256)


def test_05_normalize_unknown():
    dummy = MagicMock()
    dummy.key_size = 512
    alg, size = normalize_public_key(dummy)
    assert size == 512
    assert isinstance(alg, str)


# ═══════════════════════════════════════════════════════════
# extract_san_dns_names (2 tests)
# ═══════════════════════════════════════════════════════════

def test_06_extract_san_with_domains():
    cert = _build_self_signed_cert(
        "main.example.com",
        san_domains=["main.example.com", "www.example.com"],
    )
    sans = extract_san_dns_names(cert)
    assert sans == ["main.example.com", "www.example.com"]


def test_07_extract_san_missing_returns_empty():
    cert = _build_self_signed_cert("no-san.example.com", san_domains=None)
    assert extract_san_dns_names(cert) == []


# ═══════════════════════════════════════════════════════════
# parse_x509_certificate (10 tests)
# ═══════════════════════════════════════════════════════════

def test_08_parse_ecdsa_p256_90d():
    cert = _build_self_signed_cert("api.test", days_valid=90, offset_days=-10)
    info = parse_x509_certificate(cert, hostname="api.test", now=REF_NOW)
    assert isinstance(info, CertificateInfo)
    assert info.hostname == "api.test"
    assert info.key_algorithm == "ECDSA-P256"
    assert info.key_size == 256
    assert info.lifetime_days == pytest.approx(90.0, rel=1e-3)
    assert info.remaining_days == pytest.approx(80.0, rel=1e-3)
    assert info.is_expired is False


def test_09_parse_rsa_2048():
    cert = _build_self_signed_cert("legacy.test", days_valid=365, offset_days=-30, key_type="rsa-2048")
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.key_algorithm == "RSA-2048"
    assert info.key_size == 2048
    assert info.lifetime_days == pytest.approx(365.0, rel=1e-3)


def test_10_parse_rsa_4096():
    cert = _build_self_signed_cert("ca.test", days_valid=3650, offset_days=-100, key_type="rsa-4096")
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.key_algorithm == "RSA-4096"
    assert info.key_size == 4096
    assert info.lifetime_years == pytest.approx(3650 / 365.25, rel=1e-2)


def test_11_parse_ecdsa_p384():
    cert = _build_self_signed_cert("sec.test", days_valid=180, offset_days=-20, key_type="ecdsa-p384")
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.key_algorithm == "ECDSA-P384"
    assert info.key_size == 384


def test_12_parse_ed25519():
    cert = _build_self_signed_cert("ed.test", days_valid=60, offset_days=-5, key_type="ed25519")
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.key_algorithm == "Ed25519"
    assert info.key_size == 256


def test_13_expired_certificate():
    cert = _build_self_signed_cert("expired.test", days_valid=30, offset_days=-60)
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.is_expired is True
    assert info.remaining_days < 0


def test_14_not_expired_certificate():
    cert = _build_self_signed_cert("active.test", days_valid=90, offset_days=-10)
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.is_expired is False
    assert info.remaining_days > 0


def test_15_subject_and_issuer_rfc4514():
    cert = _build_self_signed_cert("portal.test")
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.subject == "CN=portal.test"
    assert info.issuer == "CN=portal.test"


def test_16_serial_number_hex():
    cert = _build_self_signed_cert("serial.test")
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert len(info.serial_number) > 0
    int(info.serial_number, 16)  # parses as hex


def test_17_to_dict_serialization():
    cert = _build_self_signed_cert("dict.test", san_domains=["dict.test"])
    info = parse_x509_certificate(cert, hostname="dict.test", port=8443, now=REF_NOW)
    d = info.to_dict()
    expected = {
        "hostname", "port", "subject", "issuer", "serial_number",
        "not_before", "not_after", "lifetime_days", "lifetime_years",
        "remaining_days", "is_expired", "key_algorithm", "key_size",
        "signature_algorithm", "san_dns_names",
    }
    assert set(d.keys()) == expected
    assert d["port"] == 8443


# ═══════════════════════════════════════════════════════════
# scan_host mocked (3 tests)
# ═══════════════════════════════════════════════════════════

def test_18_scan_host_mocked():
    cert = _build_self_signed_cert("mocked.test", days_valid=90, offset_days=-15)
    der = cert.public_bytes(serialization.Encoding.DER)

    mock_tls = MagicMock()
    mock_tls.getpeercert.return_value = der
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.scanner.socket.create_connection", return_value=mock_sock),
        patch("chronocert.scanner.ssl.create_default_context", return_value=mock_ctx),
    ):
        info = scan_host("mocked.test", now=REF_NOW)

    assert info.hostname == "mocked.test"
    assert info.key_algorithm == "ECDSA-P256"
    assert info.remaining_days == pytest.approx(75.0, rel=1e-3)


def test_19_parse_naive_now_treated_as_utc():
    cert = _build_self_signed_cert("tz.test", days_valid=90, offset_days=-10)
    naive = datetime(2026, 6, 1, 0, 0, 0)  # no tzinfo
    info = parse_x509_certificate(cert, now=naive)
    assert info.remaining_days == pytest.approx(80.0, rel=1e-3)


def test_20_lifetime_years_uses_365_25():
    cert = _build_self_signed_cert("leap.test", days_valid=730, offset_days=0)
    info = parse_x509_certificate(cert, now=REF_NOW)
    assert info.lifetime_years == pytest.approx(730.0 / 365.25, rel=1e-6)
