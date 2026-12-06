"""Wire-size inflation: ECDSA/RSA → ML-DSA-65.

Sizes from:
- FIPS 204 (ML-DSA): signature 3,309 B, public key 1,952 B (ML-DSA-65)
- RFC 8446 (TLS 1.3): ECDSA-P256 sig 72 B, pubkey 64 B
- RFC 8017 (RSA): RSA-2048 sig 256 B, pubkey 270 B

Per-certificate overhead = signature + public key.
For a 3-cert chain, total = 3 × (sig + pubkey).
"""

from __future__ import annotations

from typing import TypedDict


class CertSizes(TypedDict):
    sig: int
    pubkey: int


# Signature + public key sizes (bytes)
SIZES: dict[str, CertSizes] = {
    "RSA-2048": {"sig": 256, "pubkey": 270},
    "RSA-4096": {"sig": 512, "pubkey": 526},
    "ECDSA-P256": {"sig": 72, "pubkey": 64},
    "ECDSA-P384": {"sig": 104, "pubkey": 96},
    "Ed25519": {"sig": 64, "pubkey": 32},
    "ML-DSA-44": {"sig": 2420, "pubkey": 1312},
    "ML-DSA-65": {"sig": 3309, "pubkey": 1952},
    "ML-DSA-87": {"sig": 4627, "pubkey": 2592},
}

IW10_BYTES = 14_480


def cert_size(alg: str) -> int:
    """Return the per-cert wire size (sig + pubkey) for an algorithm.

    >>> cert_size("ECDSA-P256")
    136
    >>> cert_size("ML-DSA-65")
    5261
    """
    if alg not in SIZES:
        raise ValueError(f"Unknown algorithm: {alg}")
    s = SIZES[alg]
    return s["sig"] + s["pubkey"]


def chain_wire_size(
    chain_algs: list[str],
    target_alg: str = "ML-DSA-65",
) -> dict:
    """Compute wire-size inflation for a full chain.

    Parameters
    ----------
    chain_algs : list[str]
        Algorithms per cert in the current chain (leaf → root).
    target_alg : str
        Target algorithm for migration (default ML-DSA-65).

    Returns
    -------
    dict
        current_bytes, target_bytes, inflation_bytes, inflation_pct,
        per_cert_breakdown, target_alg, cert_count.
    """
    current_total = 0
    target_total = 0
    breakdown = []

    for alg in chain_algs:
        cur = cert_size(alg)
        tgt = cert_size(target_alg)
        current_total += cur
        target_total += tgt
        breakdown.append({
            "alg": alg,
            "current_bytes": cur,
            "target_bytes": tgt,
            "delta_bytes": tgt - cur,
        })

    inflation = target_total - current_total
    pct = (inflation / current_total * 100) if current_total > 0 else 0.0

    return {
        "chain_algs": list(chain_algs),
        "target_alg": target_alg,
        "cert_count": len(chain_algs),
        "current_bytes": current_total,
        "target_bytes": target_total,
        "inflation_bytes": inflation,
        "inflation_pct": round(pct, 2),
        "per_cert": breakdown,
    }


def iw10_breach_current(chain_algs: list[str]) -> bool:
    """Return True if the *current* chain exceeds IW10 (14,480 B).

    >>> iw10_breach_current(["ECDSA-P256"] * 3)
    False
    >>> iw10_breach_current(["RSA-4096"] * 3)
    False
    """
    current_bytes = sum(cert_size(a) for a in chain_algs)
    return current_bytes > IW10_BYTES


def iw10_breach_target(chain_algs: list[str], target_alg: str = "ML-DSA-65") -> bool:
    """Return True if the *migrated* chain exceeds IW10 (14,480 B).

    >>> iw10_breach_target(["ECDSA-P256"] * 3, "ML-DSA-65")
    True
    >>> iw10_breach_target(["ECDSA-P256"] * 3, "ML-DSA-44")
    False
    """
    target_bytes = sum(cert_size(target_alg) for _ in chain_algs)
    return target_bytes > IW10_BYTES


def iw10_breach(chain_algs: list[str], target_alg: str = "ML-DSA-65") -> bool:
    """Return True if the *current* chain OR *migrated* chain exceeds IW10.

    This is the conservative check: "is there any IW10 breach (now or after migration)?"

    >>> iw10_breach(["ECDSA-P256"] * 3)
    True   # current OK, but ML-DSA-65 target exceeds
    """
    return iw10_breach_current(chain_algs) or iw10_breach_target(chain_algs, target_alg)
