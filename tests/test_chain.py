"""Tests for chronocert.chain (20 tests)."""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
from cryptography.x509.oid import NameOID

from chronocert.chain import (
    ChainInfo,
    analyze_chain,
    fetch_chain,
    scan_chain,
)


REF_NOW = datetime(2026, 6, 1, 0, 0, 0, tzinfo=timezone.utc)


def _build_cert(
    cn: str,
    days_valid: int,
    offset_days: int = 0,
    key_type: str = "ecdsa-p256",
    issuer_cn: str | None = None,
    is_ca: bool = False,
    path_length: int | None = None,
) -> x509.Certificate:
    not_before = REF_NOW + timedelta(days=offset_days)
    not_after = not_before + timedelta(days=days_valid)

    if key_type == "rsa-2048":
        pk = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        h = hashes.SHA256()
    elif key_type == "rsa-4096":
        pk = rsa.generate_private_key(public_exponent=65537, key_size=4096)
        h = hashes.SHA384()
    elif key_type == "ed25519":
        pk = ed25519.Ed25519PrivateKey.generate()
        h = None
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


# ═══════════════════════════════════════════════════════════
# analyze_chain (13 tests)
# ═══════════════════════════════════════════════════════════

def test_01_single_leaf_chain():
    cert = _build_cert("leaf.test", days_valid=90)
    info = analyze_chain([cert], hostname="leaf.test", now=REF_NOW)
    assert isinstance(info, ChainInfo)
    assert info.chain_length == 1
    assert info.weakest_link_index == 0
    assert info.max_lifetime_years == pytest.approx(90 / 365.25, rel=1e-3)


def test_02_two_cert_chain():
    leaf = _build_cert("leaf.test", days_valid=90)
    inter = _build_cert(
        "inter.test", days_valid=1825, key_type="rsa-2048",
        issuer_cn="root.test", is_ca=True, path_length=0,
    )
    info = analyze_chain([leaf, inter], hostname="leaf.test", now=REF_NOW)
    assert info.chain_length == 2
    assert info.weakest_link_index == 1  # intermediate longer-lived


def test_03_three_cert_chain():
    leaf = _build_cert("leaf.test", days_valid=90)
    inter = _build_cert(
        "inter.test", days_valid=1825, key_type="rsa-2048",
        issuer_cn="root.test", is_ca=True, path_length=0,
    )
    root = _build_cert(
        "root.test", days_valid=7300, key_type="rsa-4096",
        issuer_cn="root.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter, root], hostname="leaf.test", now=REF_NOW)
    assert info.chain_length == 3
    assert info.weakest_link_index == 2
    assert info.has_root_in_chain is True


def test_04_root_absent():
    leaf = _build_cert("leaf.test", days_valid=90)
    inter = _build_cert(
        "inter.test", days_valid=1825,
        issuer_cn="root.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter], hostname="leaf.test", now=REF_NOW)
    assert info.has_root_in_chain is False
    assert any("root not in chain" in n for n in info.notes)


def test_05_weakest_link_short_leaf():
    leaf = _build_cert("leaf.test", days_valid=30)
    inter = _build_cert(
        "inter.test", days_valid=365,
        issuer_cn="inter.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter], hostname="leaf.test", now=REF_NOW)
    assert info.weakest_link_index == 1


def test_06_weakest_link_skips_short_leaf():
    leaf = _build_cert("leaf.test", days_valid=7)
    inter = _build_cert(
        "inter.test", days_valid=3650, key_type="rsa-4096",
        issuer_cn="inter.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter], hostname="leaf.test", now=REF_NOW)
    assert info.weakest_link_index == 1
    assert info.max_lifetime_years == pytest.approx(3650 / 365.25, rel=1e-2)


def test_07_mixed_key_algorithms():
    leaf = _build_cert("leaf.test", days_valid=90, key_type="ecdsa-p256")
    inter = _build_cert(
        "inter.test", days_valid=1825, key_type="rsa-2048",
        issuer_cn="inter.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter], hostname="leaf.test", now=REF_NOW)
    assert info.certificates[0].key_algorithm == "ECDSA-P256"
    assert info.certificates[1].key_algorithm == "RSA-2048"


def test_08_empty_chain_raises():
    with pytest.raises(ValueError, match="empty"):
        analyze_chain([], hostname="x")


def test_09_notes_contain_roles():
    leaf = _build_cert("leaf.test", days_valid=90)
    inter = _build_cert(
        "inter.test", days_valid=1825,
        issuer_cn="inter.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter], hostname="leaf.test", now=REF_NOW)
    joined = " ".join(info.notes)
    assert "leaf" in joined
    assert "intermediate" in joined or "root" in joined


def test_10_chain_info_to_dict():
    leaf = _build_cert("leaf.test", days_valid=90)
    info = analyze_chain([leaf], hostname="leaf.test", now=REF_NOW)
    d = info.to_dict()
    assert set(d.keys()) == {
        "hostname", "port", "chain_length", "certificates",
        "weakest_link_index", "max_lifetime_years",
        "has_root_in_chain", "notes",
    }
    assert d["chain_length"] == 1
    assert isinstance(d["certificates"][0], dict)


def test_11_hostname_propagates():
    leaf = _build_cert("leaf.test", days_valid=90)
    inter = _build_cert(
        "inter.test", days_valid=365,
        issuer_cn="inter.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter], hostname="leaf.test", now=REF_NOW)
    assert info.certificates[0].hostname == "leaf.test"
    assert info.certificates[1].hostname == "chain[1]"


def test_12_single_root_chain():
    root = _build_cert(
        "root.test", days_valid=7300, key_type="rsa-4096",
        issuer_cn="root.test", is_ca=True,
    )
    info = analyze_chain([root], hostname="root.test", now=REF_NOW)
    assert info.chain_length == 1
    assert info.has_root_in_chain is True


def test_13_chain_of_four():
    leaf = _build_cert("leaf.test", days_valid=90)
    inter1 = _build_cert("i1.test", days_valid=365, is_ca=True)
    inter2 = _build_cert("i2.test", days_valid=1825, is_ca=True)
    root = _build_cert(
        "root.test", days_valid=7300, key_type="rsa-4096",
        issuer_cn="root.test", is_ca=True,
    )
    info = analyze_chain([leaf, inter1, inter2, root], hostname="leaf.test", now=REF_NOW)
    assert info.chain_length == 4
    assert info.weakest_link_index == 3


# ═══════════════════════════════════════════════════════════
# fetch_chain (3 tests)
# ═══════════════════════════════════════════════════════════

def test_14_fetch_chain_verified():
    leaf = _build_cert("leaf.test", days_valid=90)
    der = leaf.public_bytes(serialization.Encoding.DER)

    mock_tls = MagicMock()
    mock_tls.get_verified_chain.return_value = [der]
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    ):
        chain = fetch_chain("leaf.test")

    assert len(chain) == 1
    assert isinstance(chain[0], x509.Certificate)


def test_15_fetch_chain_unverified_fallback():
    leaf = _build_cert("leaf.test", days_valid=90)
    der = leaf.public_bytes(serialization.Encoding.DER)

    mock_tls = MagicMock()
    del mock_tls.get_verified_chain
    mock_tls.get_unverified_chain.return_value = [der]
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    ):
        chain = fetch_chain("leaf.test")

    assert len(chain) == 1


def test_16_fetch_chain_peer_fallback():
    leaf = _build_cert("leaf.test", days_valid=90)
    der = leaf.public_bytes(serialization.Encoding.DER)

    mock_tls = MagicMock()
    del mock_tls.get_verified_chain
    del mock_tls.get_unverified_chain
    mock_tls.getpeercert.return_value = der
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    ):
        chain = fetch_chain("leaf.test")

    assert len(chain) == 1


# ═══════════════════════════════════════════════════════════
# scan_chain (4 tests)
# ═══════════════════════════════════════════════════════════

def test_17_scan_chain_end_to_end():
    leaf = _build_cert("leaf.test", days_valid=90)
    inter = _build_cert(
        "inter.test", days_valid=1825,
        issuer_cn="inter.test", is_ca=True,
    )
    ders = [
        leaf.public_bytes(serialization.Encoding.DER),
        inter.public_bytes(serialization.Encoding.DER),
    ]
    mock_tls = MagicMock()
    mock_tls.get_verified_chain.return_value = ders
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    ):
        info = scan_chain("leaf.test", now=REF_NOW)

    assert info.chain_length == 2
    assert info.weakest_link_index == 1


def test_18_scan_chain_port():
    leaf = _build_cert("leaf.test", days_valid=90)
    der = leaf.public_bytes(serialization.Encoding.DER)
    mock_tls = MagicMock()
    mock_tls.get_verified_chain.return_value = [der]
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    ):
        info = scan_chain("leaf.test", port=8443, now=REF_NOW)

    assert info.port == 8443


def test_19_scan_chain_expired_leaf():
    leaf = _build_cert("leaf.test", days_valid=30, offset_days=-100)
    der = leaf.public_bytes(serialization.Encoding.DER)
    mock_tls = MagicMock()
    mock_tls.get_verified_chain.return_value = [der]
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    ):
        info = scan_chain("leaf.test", now=REF_NOW)

    assert info.certificates[0].is_expired is True


def test_20_scan_chain_ed25519():
    leaf = _build_cert("leaf.test", days_valid=90, key_type="ed25519")
    der = leaf.public_bytes(serialization.Encoding.DER)
    mock_tls = MagicMock()
    mock_tls.get_verified_chain.return_value = [der]
    mock_tls.__enter__.return_value = mock_tls
    mock_ctx = MagicMock()
    mock_ctx.wrap_socket.return_value = mock_tls
    mock_sock = MagicMock()
    mock_sock.__enter__.return_value = mock_sock

    with (
        patch("chronocert.chain.socket.create_connection", return_value=mock_sock),
        patch("chronocert.chain.ssl.create_default_context", return_value=mock_ctx),
    ):
        info = scan_chain("leaf.test", now=REF_NOW)

    assert info.certificates[0].key_algorithm == "Ed25519"
