# Changelog

All notable changes to ChronoCert are documented here.

---

## [Unreleased]

### Planned
- `mosca.py` — corrected Mosca equation (T_cert vs Y_data)
- `sectors.py` — sector profiles (Y_data, X)
- `classifier.py` — risk labels
- `wire_size.py` — ML-DSA inflation
- `cli.py` — `chronocert scan/chain/report`
- 80 more tests (total 100)

---

## [0.1.0] — 2026-12-05

**DOI**: [10.5281/zenodo.24852108](https://doi.org/10.5281/zenodo.24852108)

### Added
- **`scanner.py`** — leaf certificate scanner (ssl + cryptography)
  - `parse_x509_certificate`, `fetch_leaf_certificate`, `scan_host`
  - `normalize_public_key` — canonical labels (RSA-2048, ECDSA-P256, Ed25519)
  - `extract_san_dns_names`
- **`chain.py`** — full certificate chain analyzer
  - `analyze_chain`, `fetch_chain`, `scan_chain`
  - `ChainInfo` with `weakest_link_index`, `has_root_in_chain`
- **`tests/test_scanner.py`** — 20 deterministic tests (no network)
- **`tests/test_chain.py`** — 20 deterministic tests (no network)

### Fixed
- `normalize_public_key`: strip `R1` from `P256R1` → `P256`
- `signature_algorithm_oid._name`: fallback to `dotted_string`

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
