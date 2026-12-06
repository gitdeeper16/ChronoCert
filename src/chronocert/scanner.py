"""TLS certificate scanner using standard library ssl/socket and cryptography."""

from __future__ import annotations

import socket
import ssl
from dataclasses import dataclass
from datetime import datetime, timezone

from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import dsa, ec, ed25519, ed448, rsa


@dataclass(frozen=True)
class CertificateInfo:
    """Normalized metadata extracted from an X.509 certificate."""

    hostname: str
    port: int
    subject: str
    issuer: str
    serial_number: str
    not_before: datetime
    not_after: datetime
    lifetime_days: float
    lifetime_years: float
    remaining_days: float
    is_expired: bool
    key_algorithm: str
    key_size: int | None
    signature_algorithm: str
    san_dns_names: list[str]

    def to_dict(self) -> dict:
        return {
            "hostname": self.hostname,
            "port": self.port,
            "subject": self.subject,
            "issuer": self.issuer,
            "serial_number": self.serial_number,
            "not_before": self.not_before.isoformat(),
            "not_after": self.not_after.isoformat(),
            "lifetime_days": round(self.lifetime_days, 4),
            "lifetime_years": round(self.lifetime_years, 6),
            "remaining_days": round(self.remaining_days, 4),
            "is_expired": self.is_expired,
            "key_algorithm": self.key_algorithm,
            "key_size": self.key_size,
            "signature_algorithm": self.signature_algorithm,
            "san_dns_names": self.san_dns_names,
        }


def normalize_public_key(public_key: object) -> tuple[str, int | None]:
    """Map cryptography public key objects to canonical algorithm labels and sizes."""
    if isinstance(public_key, rsa.RSAPublicKey):
        return f"RSA-{public_key.key_size}", public_key.key_size
    if isinstance(public_key, ec.EllipticCurvePublicKey):
        curve_name = public_key.curve.name.upper().replace("-", "")
        if curve_name.startswith("SECP"):
            curve_name = curve_name.replace("SECP", "P")
            if curve_name.endswith("R1"):
                curve_name = curve_name[:-2]
        return f"ECDSA-{curve_name}", public_key.key_size
    if isinstance(public_key, ed25519.Ed25519PublicKey):
        return "Ed25519", 256
    if isinstance(public_key, ed448.Ed448PublicKey):
        return "Ed448", 456
    if isinstance(public_key, dsa.DSAPublicKey):
        return f"DSA-{public_key.key_size}", public_key.key_size
    key_size = getattr(public_key, "key_size", None)
    return type(public_key).__name__, key_size


def extract_san_dns_names(cert: x509.Certificate) -> list[str]:
    """Extract Subject Alternative Name (SAN) DNS entries if present."""
    try:
        san_ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
        return list(san_ext.value.get_values_for_type(x509.DNSName))
    except x509.ExtensionNotFound:
        return []


def _signature_algorithm_name(cert: x509.Certificate) -> str:
    """Return a readable signature algorithm name (with fallback)."""
    try:
        oid_name = cert.signature_algorithm_oid._name
    except AttributeError:
        oid_name = cert.signature_algorithm_oid.dotted_string
    hash_name = cert.signature_hash_algorithm.name.upper() if cert.signature_hash_algorithm else "UNKNOWN"
    return f"{oid_name} ({hash_name})"


def parse_x509_certificate(
    cert: x509.Certificate,
    hostname: str = "unknown",
    port: int = 443,
    now: datetime | None = None,
) -> CertificateInfo:
    """Parse an x509.Certificate object into a structured CertificateInfo record."""
    ref_time = now or datetime.now(timezone.utc)
    if ref_time.tzinfo is None:
        ref_time = ref_time.replace(tzinfo=timezone.utc)

    not_before = cert.not_valid_before_utc
    not_after = cert.not_valid_after_utc

    lifetime_delta = not_after - not_before
    lifetime_days = lifetime_delta.total_seconds() / 86400.0
    lifetime_years = lifetime_days / 365.25
    remaining_days = (not_after - ref_time).total_seconds() / 86400.0

    key_alg, key_size = normalize_public_key(cert.public_key())

    return CertificateInfo(
        hostname=hostname,
        port=port,
        subject=cert.subject.rfc4514_string(),
        issuer=cert.issuer.rfc4514_string(),
        serial_number=format(cert.serial_number, "x"),
        not_before=not_before,
        not_after=not_after,
        lifetime_days=lifetime_days,
        lifetime_years=lifetime_years,
        remaining_days=remaining_days,
        is_expired=ref_time > not_after,
        key_algorithm=key_alg,
        key_size=key_size,
        signature_algorithm=_signature_algorithm_name(cert),
        san_dns_names=extract_san_dns_names(cert),
    )


def fetch_leaf_certificate(
    hostname: str,
    port: int = 443,
    timeout: float = 10.0,
) -> x509.Certificate:
    """Connect to hostname:port over TLS and return the peer leaf X.509 certificate."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    with socket.create_connection((hostname, port), timeout=timeout) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as tls_sock:
            der_cert = tls_sock.getpeercert(binary_form=True)
            if der_cert is None:
                raise RuntimeError(f"No peer certificate presented by {hostname}:{port}")
            return x509.load_der_x509_certificate(der_cert)


def scan_host(
    hostname: str,
    port: int = 443,
    timeout: float = 10.0,
    now: datetime | None = None,
) -> CertificateInfo:
    """Fetch and parse the leaf certificate for a target host."""
    cert = fetch_leaf_certificate(hostname=hostname, port=port, timeout=timeout)
    return parse_x509_certificate(cert=cert, hostname=hostname, port=port, now=now)
