"""Full TLS certificate chain analysis: Leaf → Intermediate → Root."""

from __future__ import annotations

import socket
import ssl
from dataclasses import dataclass
from datetime import datetime

from cryptography import x509

from chronocert.scanner import CertificateInfo, parse_x509_certificate


@dataclass(frozen=True)
class ChainInfo:
    """Full chain analysis result."""

    hostname: str
    port: int
    chain_length: int
    certificates: list[CertificateInfo]
    weakest_link_index: int
    max_lifetime_years: float
    has_root_in_chain: bool
    notes: list[str]

    def to_dict(self) -> dict:
        return {
            "hostname": self.hostname,
            "port": self.port,
            "chain_length": self.chain_length,
            "certificates": [c.to_dict() for c in self.certificates],
            "weakest_link_index": self.weakest_link_index,
            "max_lifetime_years": round(self.max_lifetime_years, 6),
            "has_root_in_chain": self.has_root_in_chain,
            "notes": self.notes,
        }


def _get_basic_constraints(cert: x509.Certificate) -> tuple[bool, int | None]:
    """Return (is_ca, path_length) or (False, None) if extension missing."""
    try:
        bc = cert.extensions.get_extension_for_class(x509.BasicConstraints)
        return bc.value.ca, bc.value.path_length
    except x509.ExtensionNotFound:
        return False, None


def analyze_chain(
    chain: list[x509.Certificate],
    hostname: str = "unknown",
    port: int = 443,
    now: datetime | None = None,
) -> ChainInfo:
    """Analyze a full certificate chain and identify the weakest link."""
    if not chain:
        raise ValueError("Certificate chain is empty")

    notes: list[str] = []
    certs_info: list[CertificateInfo] = []

    for i, cert in enumerate(chain):
        info = parse_x509_certificate(
            cert=cert,
            hostname=hostname if i == 0 else f"chain[{i}]",
            port=port,
            now=now,
        )
        is_ca, path_length = _get_basic_constraints(cert)
        certs_info.append(info)

        if i == 0:
            notes.append(f"[0] leaf: {info.subject} ({info.key_algorithm})")
        elif is_ca:
            role = "intermediate" if i < len(chain) - 1 else "root"
            notes.append(
                f"[{i}] {role}: {info.subject} ({info.key_algorithm}, pathlen={path_length})"
            )
        else:
            notes.append(f"[{i}] non-CA: {info.subject} ({info.key_algorithm})")

    lifetimes = [c.lifetime_years for c in certs_info]
    weakest_idx = max(range(len(lifetimes)), key=lambda i: lifetimes[i])

    has_root = False
    if chain:
        last = chain[-1]
        try:
            has_root = last.subject == last.issuer
        except Exception:
            has_root = False

    if not has_root:
        notes.append("root not in chain (server omitted it; trust anchor is local)")

    return ChainInfo(
        hostname=hostname,
        port=port,
        chain_length=len(certs_info),
        certificates=certs_info,
        weakest_link_index=weakest_idx,
        max_lifetime_years=lifetimes[weakest_idx],
        has_root_in_chain=has_root,
        notes=notes,
    )


def fetch_chain(hostname: str, port: int = 443, timeout: float = 10.0) -> list[x509.Certificate]:
    """Fetch full TLS chain (leaf + intermediates) from a server."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    with socket.create_connection((hostname, port), timeout=timeout) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as tls_sock:
            chain_der = None
            if hasattr(tls_sock, "get_verified_chain"):
                chain_der = tls_sock.get_verified_chain()
            elif hasattr(tls_sock, "get_unverified_chain"):
                chain_der = tls_sock.get_unverified_chain()
            else:
                der = tls_sock.getpeercert(binary_form=True)
                chain_der = [der] if der else []
            return [x509.load_der_x509_certificate(d) for d in chain_der]


def scan_chain(
    hostname: str,
    port: int = 443,
    timeout: float = 10.0,
    now: datetime | None = None,
) -> ChainInfo:
    """Fetch + analyze a full certificate chain."""
    chain = fetch_chain(hostname, port, timeout)
    return analyze_chain(chain, hostname=hostname, port=port, now=now)
