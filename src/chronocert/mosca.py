"""Corrected Mosca equation: T_cert vs Y_data.

The standard Mosca margin is:

    X + Y > Z  →  exposed

where X = migration time, Y = data shelf-life, Z = CRQC horizon.

This conflates two distinct Y's:

- T_cert : certificate lifetime (identity-forgery exposure)
- Y_data : data shelf-life (harvest-now-decrypt-later exposure)

ChronoCert separates them:

    Exposure = (T_cert + X > Z) OR (Y_data + X > Z)

Both margins are returned; the caller decides which to use.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MoscaResult:
    """Result of the corrected Mosca calculation."""

    # Inputs
    T_cert: float
    Y_data: float
    X: float
    Z: float

    # Derived
    identity_margin: float  # Z - (T_cert + X)
    hndl_margin: float       # Z - (Y_data + X)
    identity_exposed: bool
    hndl_exposed: bool
    overall_exposed: bool

    # Labels
    identity_label: str      # "safe" | "exposed"
    hndl_label: str          # "safe" | "exposed"
    overall_label: str       # "safe" | "identity-only" | "hndl-only" | "both"

    def to_dict(self) -> dict:
        return {
            "T_cert": self.T_cert,
            "Y_data": self.Y_data,
            "X": self.X,
            "Z": self.Z,
            "identity_margin": round(self.identity_margin, 4),
            "hndl_margin": round(self.hndl_margin, 4),
            "identity_exposed": self.identity_exposed,
            "hndl_exposed": self.hndl_exposed,
            "overall_exposed": self.overall_exposed,
            "identity_label": self.identity_label,
            "hndl_label": self.hndl_label,
            "overall_label": self.overall_label,
        }


def mosca_margin(
    T_cert: float,
    Y_data: float,
    X: float,
    Z: float,
) -> MoscaResult:
    """Compute the corrected Mosca margin on both axes.

    Parameters
    ----------
    T_cert : float
        Certificate lifetime in years (identity-forgery exposure).
    Y_data : float
        Data shelf-life in years (HNDL exposure).
    X : float
        Migration time in years (sector-specific).
    Z : float
        CRQC horizon in years (swept parameter).

    Returns
    -------
    MoscaResult
        Both margins, exposure flags, and labels.

    Examples
    --------
    >>> r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    >>> r.identity_exposed
    False
    >>> r.hndl_exposed
    True
    >>> r.overall_label
    'hndl-only'
    """
    identity_margin = Z - (T_cert + X)
    hndl_margin = Z - (Y_data + X)

    identity_exposed = identity_margin < 0
    hndl_exposed = hndl_margin < 0

    if not identity_exposed and not hndl_exposed:
        overall_label = "safe"
    elif identity_exposed and not hndl_exposed:
        overall_label = "identity-only"
    elif not identity_exposed and hndl_exposed:
        overall_label = "hndl-only"
    else:
        overall_label = "both"

    return MoscaResult(
        T_cert=T_cert,
        Y_data=Y_data,
        X=X,
        Z=Z,
        identity_margin=identity_margin,
        hndl_margin=hndl_margin,
        identity_exposed=identity_exposed,
        hndl_exposed=hndl_exposed,
        overall_exposed=identity_exposed or hndl_exposed,
        identity_label="exposed" if identity_exposed else "safe",
        hndl_label="exposed" if hndl_exposed else "safe",
        overall_label=overall_label,
    )


def classify_risk(result: MoscaResult) -> str:
    """Return a human-readable risk label.

    >>> r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    >>> classify_risk(r)
    'HNDL-exposed (data shelf-life exceeds CRQC horizon)'
    """
    mapping = {
        "safe": "safe (both margins positive)",
        "identity-only": "identity-forgery exposed (cert lifetime exceeds CRQC horizon)",
        "hndl-only": "HNDL-exposed (data shelf-life exceeds CRQC horizon)",
        "both": "urgent (both identity and HNDL exposed)",
    }
    return mapping[result.overall_label]
