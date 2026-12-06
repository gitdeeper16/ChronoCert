"""ChronoCert — Measuring quantum exposure of live TLS certificate chains.

ChronoCert separates two distinct risk axes that the standard Mosca
margin conflates:

- T_cert : identity-forgery exposure (certificate lifetime)
- Y_data : harvest-now-decrypt-later exposure (data shelf-life)

The corrected form is:

    Exposure = (T_cert + X > Z) OR (Y_data + X > Z)

where X is the migration time and Z is the CRQC horizon.
"""

__version__ = "0.1.0"
__author__ = "Samir Baladi"
__email__ = "gitdeeper@gmail.com"
__license__ = "MIT"
__doi__ = "10.5281/zenodo.24852108"

# Lazy imports (avoid ImportError if modules not yet created)
try:
    from chronocert.scanner import (
        CertificateInfo,
        fetch_leaf_certificate,
        normalize_public_key,
        parse_x509_certificate,
        scan_host,
    )
    _scanner_ok = True
except ImportError:
    _scanner_ok = False

try:
    from chronocert.chain import (
        ChainInfo,
        analyze_chain,
        fetch_chain,
        scan_chain,
    )
    _chain_ok = True
except ImportError:
    _chain_ok = False

try:
    from chronocert.mosca import (
        mosca_margin,
        classify_risk,
    )
    _mosca_ok = True
except ImportError:
    _mosca_ok = False

try:
    from chronocert.sectors import (
        SECTORS,
        get_sector,
    )
    _sectors_ok = True
except ImportError:
    _sectors_ok = False

try:
    from chronocert.wire_size import (
        chain_wire_size,
    )
    _wire_ok = True
except ImportError:
    _wire_ok = False

try:
    from chronocert.classifier import (
        RiskLevel,
        classify_chain,
    )
    _classifier_ok = True
except ImportError:
    _classifier_ok = False

__all__ = [
    "__version__",
    "__author__",
    "__doi__",
]

if _scanner_ok:
    __all__.extend([
        "CertificateInfo",
        "fetch_leaf_certificate",
        "normalize_public_key",
        "parse_x509_certificate",
        "scan_host",
    ])
if _chain_ok:
    __all__.extend(["ChainInfo", "analyze_chain", "fetch_chain", "scan_chain"])
if _mosca_ok:
    __all__.extend(["mosca_margin", "classify_risk"])
if _sectors_ok:
    __all__.extend(["SECTORS", "get_sector"])
if _wire_ok:
    __all__.extend(["chain_wire_size"])
if _classifier_ok:
    __all__.extend(["RiskLevel", "classify_chain"])
