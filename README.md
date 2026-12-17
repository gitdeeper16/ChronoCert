<div align="center">

# ChronoCert

### Measuring quantum exposure of live TLS certificate chains

*Separating identity-forgery exposure (`T_cert`) from harvest-now-decrypt-later exposure (`Y_data`): a corrected Mosca margin for PKI.*

[![PyPI](https://img.shields.io/badge/PyPI-chronocert-gold.svg)](https://pypi.org/project/chronocert/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo-10.5281%2Fzenodo.24852108-blue)](https://doi.org/10.5281/zenodo.24852108)
[![Figshare DOI](https://img.shields.io/badge/Figshare-10.6084%2Fm9.figshare.35233909-blue)](https://doi.org/10.6084/m9.figshare.35233909)
[![OSF Preregistration](https://img.shields.io/badge/OSF-10.17605%2FOSF.IO%2F6XRCY-green)](https://doi.org/10.17605/OSF.IO/6XRCY)
[![Tests](https://img.shields.io/badge/tests-106%20passed-brightgreen)](#verification)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0003--8903--0029-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0009-0003-8903-0029)
[![Status](https://img.shields.io/badge/Status-Alpha-orange)](#scope-and-limitations)

[GitHub](https://github.com/gitdeeper16/ChronoCert) ·
[GitLab](https://gitlab.com/gitdeeper16/ChronoCert) ·
[Gitea](https://gitea.com/gitdeeper16/ChronoCert) ·
[Codeberg](https://codeberg.org/gitdeeper16/ChronoCert) ·
[Bitbucket](https://bitbucket.org/gitdeeper16/ChronoCert) ·
[PyPI](https://pypi.org/project/chronocert/) ·
[Zenodo](https://doi.org/10.5281/zenodo.24852108) ·
[Figshare](https://doi.org/10.6084/m9.figshare.35233909) ·
[OSF](https://doi.org/10.17605/OSF.IO/6XRCY)

</div>

---

## Contents

- [Overview](#overview)
- [Why ChronoCert](#why-chronocert)
- [Features](#features)
- [Research questions](#research-questions)
- [Installation](#installation)
- [Quickstart](#quickstart)
- [Figures](#figures)
- [Repository structure](#repository-structure)
- [Verification](#verification)
- [Scope and limitations](#scope-and-limitations)
- [Related work in this series](#related-work-in-this-series)
- [Citation](#citation)
- [Author](#author)
- [License](#license)

---

## Overview

**ChronoCert** measures the **quantum exposure** of live TLS certificate chains. It is built around one question:

> *Given my certificate chain, my sector's data shelf-life, and a quantum-computing horizon, how exposed am I, and which link in the chain is the weakest?*

ChronoCert is **not** a general-purpose TLS scanner. It is a **quantum-risk audit** for PKI.

---

## Why ChronoCert

Classical public-key cryptography (RSA, ECDSA) is broken by Shor's algorithm on a sufficiently large fault-tolerant quantum computer. The **harvest-now-decrypt-later (HNDL)** threat makes the question urgent: adversaries can record encrypted traffic today and decrypt it once a **cryptographically relevant quantum computer (CRQC)** exists.

The **Mosca inequality** formalizes the timing risk:

```text
X + Y > Z   →   exposed
```

where, in this repository:

| Symbol | Meaning |
|:-:|---|
| `X` | Migration time (years) |
| `Y` | Data shelf-life (years) |
| `Z` | CRQC horizon (years), treated as a scenario parameter, not a forecast |

> **Notation note.** The symbols `X` and `Y` are used here as `X` = migration time and `Y` = shelf-life. The companion QuantGuard papers use the opposite assignment. Check which convention a document uses before comparing numbers across the series.

**The standard form conflates two different quantities.** A single `Y` hides the difference between how long a certificate can be abused for forgery and how long recorded data must stay confidential:

| Term | What it measures | Typical range |
|---|---|---|
| **`T_cert`** | Identity-forgery exposure (lifetime of the trust artifact) | 90 days to 10 years for leaf certificates; decades for roots |
| **`Y_data`** | HNDL exposure (data shelf-life) | 5 to 25 years |

A 90-day certificate protecting a hospital (25-year data shelf-life) is **not safe**, even though `0.25 + X < Z`.

ChronoCert therefore evaluates both axes separately:

```text
Exposure = (T_cert + X > Z)  OR  (Y_data + X > Z)
```

Equivalently, with a horizon `Z`, it reports two margins:

```text
M_cert = Z - (T_cert + X)
M_data = Z - (Y_data + X)
```

A negative margin on either axis means exposure on that axis.

---

## Features

| Component | Description |
|---|---|
| **Scanner** | Fetches the leaf certificate and extracts key type, lifetime and SAN |
| **Chain analyzer** | Analyzes the full chain (leaf → intermediate → root) and identifies the weakest link |
| **Mosca engine** | Computes both exposure axes (`T_cert`, `Y_data`) |
| **Sector profiles** | `Y_data` and `X` per sector (financial, health, government, and others) |
| **Wire-size model** | Estimates chain-size inflation when migrating to ML-DSA-65 |
| **Risk classifier** | Five labels: `safe`, `identity-only`, `hndl-only`, `both`, `urgent` |

---

## Research questions

- **RQ1.** What is the real distribution of certificate-chain lifetimes and signature algorithms across sensitive sectors?
- **RQ2.** What fraction of organizations have a negative Mosca margin when sector-specific `Y_data` and intermediate-CA lifetimes are considered?
- **RQ3.** What is the wire-size overhead per sector when migrating to hybrid or pure ML-DSA chains?

---

## Installation

**From PyPI**

```bash
pip install chronocert
```

**From source**

```bash
git clone https://github.com/gitdeeper16/ChronoCert.git
cd ChronoCert
pip install -e ".[dev,analysis]"
```

Requires Python 3.10 or later.

---

## Quickstart

**Command line**

```bash
# Scan a single host (leaf only)
chronocert scan example.com

# Full chain + Mosca analysis (sector-aware)
chronocert chain example.com --sector financial

# Report on multiple hosts, ranked by urgency
chronocert report example.com google.com cloudflare.com
```

**Python API**

```python
from chronocert import scanner, chain, mosca, sectors, classifier

# Fetch and analyze a full chain
result = chain.analyze("example.com", sector="ecommerce")

print(result["risk"]["risk"])                 # "identity-only"
print(result["chain"]["max_lifetime_years"])  # 23.98
```

---

## Figures

Twelve figures (300 DPI, PNG) are stored in `figures/conceptual/`. Select an image to open the full-size file.

<p align="center">
  <a href="figures/conceptual/Figure_01_ChronoCert_Mosca_Corrected.png"><img src="figures/conceptual/Figure_01_ChronoCert_Mosca_Corrected.png" alt="Figure 1: Corrected Mosca inequality" width="720"></a>
  <br><sub><b>Figure 1.</b> Corrected Mosca inequality: two exposure axes (<code>T_cert</code> vs. <code>Y_data</code>).</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_02_ChronoCert_Chain_Bottleneck.png"><img src="figures/conceptual/Figure_02_ChronoCert_Chain_Bottleneck.png" alt="Figure 2: Chain bottleneck" width="720"></a>
  <br><sub><b>Figure 2.</b> Weakest link in a TLS certificate chain (leaf → intermediate → root).</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_03_ChronoCert_Sector_Exposure.png"><img src="figures/conceptual/Figure_03_ChronoCert_Sector_Exposure.png" alt="Figure 3: Sector exposure" width="720"></a>
  <br><sub><b>Figure 3.</b> Quantum exposure by sector (6 sectors, <code>T_cert</code> vs. <code>Y_data</code>).</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_04_ChronoCert_Wire_Size_Inflation.png"><img src="figures/conceptual/Figure_04_ChronoCert_Wire_Size_Inflation.png" alt="Figure 4: Wire-size inflation" width="720"></a>
  <br><sub><b>Figure 4.</b> Wire-size inflation: ECDSA/RSA → ML-DSA-65.</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_05_ChronoCert_Risk_Matrix.png"><img src="figures/conceptual/Figure_05_ChronoCert_Risk_Matrix.png" alt="Figure 5: Risk matrix" width="720"></a>
  <br><sub><b>Figure 5.</b> Risk matrix: <code>T_cert</code> vs. <code>Y_data</code> (four quadrants).</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_06_ChronoCert_Pipeline.png"><img src="figures/conceptual/Figure_06_ChronoCert_Pipeline.png" alt="Figure 6: Analysis pipeline" width="720"></a>
  <br><sub><b>Figure 6.</b> Analysis pipeline: scan → chain → Mosca → classify → report.</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_07_ChronoCert_Tranco_Distribution.png"><img src="figures/conceptual/Figure_07_ChronoCert_Tranco_Distribution.png" alt="Figure 7: Tranco distribution" width="720"></a>
  <br><sub><b>Figure 7.</b> Distribution of certificate lifetimes (Tranco Top 10,000).</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_08_ChronoCert_Architecture.png"><img src="figures/conceptual/Figure_08_ChronoCert_Architecture.png" alt="Figure 8: Architecture" width="720"></a>
  <br><sub><b>Figure 8.</b> System architecture (layered diagram).</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_09_ChronoCert_Sensitivity_Z.png"><img src="figures/conceptual/Figure_09_ChronoCert_Sensitivity_Z.png" alt="Figure 9: Sensitivity to Z" width="720"></a>
  <br><sub><b>Figure 9.</b> Sensitivity of quantum exposure to the CRQC horizon <code>Z</code> (5 to 15 years).</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_10_ChronoCert_Migration_Priority.png"><img src="figures/conceptual/Figure_10_ChronoCert_Migration_Priority.png" alt="Figure 10: Migration priority" width="720"></a>
  <br><sub><b>Figure 10.</b> Migration priority: negative Mosca margin vs. CA bottleneck.</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_11_ChronoCert_Handshake_Budget.png"><img src="figures/conceptual/Figure_11_ChronoCert_Handshake_Budget.png" alt="Figure 11: Handshake budget" width="720"></a>
  <br><sub><b>Figure 11.</b> Handshake budget impact: certificate chain size vs. network limits.</sub>
</p>

<p align="center">
  <a href="figures/conceptual/Figure_12_ChronoCert_Seed_Stability.png"><img src="figures/conceptual/Figure_12_ChronoCert_Seed_Stability.png" alt="Figure 12: Seed stability" width="720"></a>
  <br><sub><b>Figure 12.</b> Bootstrap stability of exposure rates across seeds (box plot and confidence interval).</sub>
</p>

---

## Repository structure

```text
ChronoCert/
├── README.md
├── CHANGELOG.md
├── CITATION.cff
├── LICENSE                     # MIT
├── AUTHORS.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── INSTALL.md
├── NOTICE
├── MANIFEST.in
├── pyproject.toml
├── setup.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .gitignore
├── .dockerignore
├── .gitlab-ci.yml
├── .pre-commit-config.yaml
├── .readthedocs.yaml
│
├── docs/
│   ├── methodology.md          # Research design (RQ1-RQ3)
│   ├── sectors.md              # Sector profiles (Y_data, X)
│   └── manuscript/
│       └── ChronoCert_Research_Paper_v0.1.0.pdf
│
├── figures/
│   └── conceptual/             # Figure_01 ... Figure_12 (PNG, 300 DPI)
│
├── src/
│   └── chronocert/
│       ├── __init__.py         # Public API (version, DOI, lazy imports)
│       ├── scanner.py          # Leaf certificate scanner
│       ├── chain.py            # Full chain analyzer (leaf → root)
│       ├── mosca.py            # Corrected Mosca equation (T_cert vs Y_data)
│       ├── sectors.py          # Sector profiles (Y_data, X)
│       ├── classifier.py       # Risk classifier (5 levels)
│       ├── wire_size.py        # ML-DSA wire-size inflation
│       ├── cli.py              # CLI: scan / chain / report / info
│       └── py.typed            # PEP 561 marker
│
├── tests/
│   ├── test_mosca.py           # 25 tests
│   ├── test_sectors.py         # 15 tests
│   ├── test_wire_size.py       # 11 tests
│   ├── test_scanner.py         # 20 tests
│   ├── test_chain.py           # 20 tests
│   ├── test_classifier.py      # 10 tests
│   └── test_integration.py     # 5 tests
│
├── data/
│   ├── tranco/                 # Tranco Top 10k (not committed)
│   └── sectors.json            # Sector profiles (machine-readable)
│
└── _archive/                   # Legacy files (not used)
```

---

## Verification

### Test suite (106 tests)

```bash
pytest tests/ -q
```

```text
================= test session starts ==================
platform android -- Python 3.13.13, pytest-9.0.3, pluggy-1.6.0
configfile: pyproject.toml
plugins: cov-7.1.0, anyio-4.14.1
collected 106 items

tests/test_chain.py ....................         [ 18%]
tests/test_classifier.py ..........              [ 28%]
tests/test_integration.py .....                  [ 33%]
tests/test_mosca.py .........................    [ 56%]
tests/test_scanner.py ....................       [ 75%]
tests/test_sectors.py ...............            [ 89%]
tests/test_wire_size.py ...........              [100%]

================= 106 passed in 34.91s =================
```

### Live example (real host)

```bash
python3 -m chronocert.cli chain example.com --sector ecommerce
```

```json
{
  "chain": {
    "chain_length": 4,
    "weakest_link_index": 3,
    "max_lifetime_years": 23.98,
    "has_root_in_chain": true,
    "notes": [
      "[0] leaf: CN=example.com (ECDSA-P256)",
      "[1] intermediate: CN=Cloudflare TLS Issuing ECC CA 3 (ECDSA-P256, pathlen=0)",
      "[2] intermediate: CN=SSL.com TLS Transit ECC CA R2 (ECDSA-P384, pathlen=1)",
      "[3] root: CN=SSL.com TLS ECC Root CA 2022 (ECDSA-P384, pathlen=None)"
    ]
  },
  "risk": {
    "sector": "ecommerce",
    "T_cert": 23.98,
    "Y_data": 5.0,
    "X": 2.0,
    "Z": 8.0,
    "risk": "identity-only",
    "rank": 4,
    "recommendation": "Re-issue with shorter lifetime; migrate leaf signatures."
  }
}
```

This example illustrates the design goal: the longest-lived element of the chain is the **root CA (about 24 years)**, not the leaf (about 90 days), and ChronoCert surfaces it.

### Multi-host report

```bash
python3 -m chronocert.cli report example.com google.com cloudflare.com
```

```text
example.com:     identity-only (rank 4)
google.com:      identity-only (rank 4)
cloudflare.com:  identity-only (rank 4)
```

---

## Scope and limitations

- **Alpha software.** Interfaces and classification rules may change.
- **Audit, not scanner.** ChronoCert is a quantum-risk audit for PKI. It is not a general-purpose TLS scanner and does not measure network latency.
- **`Z` is a scenario parameter.** It is not a CRQC date forecast. Results should be read across a range of `Z`, as in Figure 9.
- **Root dominance.** Because roots live for decades, the chain-level `T_cert` can be dominated by the root CA, which a site operator cannot change. Interpret `identity-only` results together with the per-link breakdown in the `chain` output.
- **Sector profiles are modelling assumptions.** The `Y_data` and `X` values per sector (see `docs/sectors.md`) are inputs to the model, not measurements of any specific organization.
- **Wire-size figures are model outputs.** The ML-DSA-65 chain-size inflation is computed from published parameter sizes, not from measured handshakes.

---

## Related work in this series

| Work | Question | Identifier |
|---|---|---|
| **QuantGuard** (Parts I and II) | What does post-quantum migration cost? | [10.5281/zenodo.24766430](https://doi.org/10.5281/zenodo.24766430) |
| **ChronoCert** (this repository) | When is a certificate chain exposed, and where? | [10.5281/zenodo.24852108](https://doi.org/10.5281/zenodo.24852108) |
| **QuantPlan** | In what order should migration be executed? | [10.5281/zenodo.24856394](https://doi.org/10.5281/zenodo.24856394) |

---

## Citation

If you use ChronoCert in your research, please cite:

**APA**

> Baladi, S. (2026). *ChronoCert: Measuring Quantum Exposure of Live TLS Certificate Chains* (Version 0.1.0). Zenodo. https://doi.org/10.5281/zenodo.24852108

Alternative DOI (Figshare): <https://doi.org/10.6084/m9.figshare.35233909>
OSF preregistration: <https://doi.org/10.17605/OSF.IO/6XRCY>

<details>
<summary><b>BibTeX (software)</b></summary>

```bibtex
@software{baladi2026chronocert,
  author    = {Baladi, Samir},
  title     = {ChronoCert: Measuring Quantum Exposure of Live TLS Certificate Chains},
  year      = {2026},
  version   = {0.1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24852108},
  url       = {https://doi.org/10.5281/zenodo.24852108},
  note      = {Alternative DOI (Figshare): 10.6084/m9.figshare.35233909. OSF Preregistration: 10.17605/OSF.IO/6XRCY}
}
```

</details>

<details>
<summary><b>BibTeX (Python package)</b></summary>

```bibtex
@misc{baladi2026chronocert_pypi,
  author       = {Baladi, Samir},
  title        = {{chronocert}: Python Package for ChronoCert},
  year         = {2026},
  month        = dec,
  howpublished = {Python Package Index (PyPI)},
  url          = {https://pypi.org/project/chronocert/},
  note         = {Install: pip install chronocert. Import name: chronocert. MIT License.}
}
```

</details>

**Related identifiers**

| Resource | Identifier | Type |
|---|---|:-:|
| Zenodo (ChronoCert) | [10.5281/zenodo.24852108](https://doi.org/10.5281/zenodo.24852108) | DOI |
| Figshare (ChronoCert) | [10.6084/m9.figshare.35233909](https://doi.org/10.6084/m9.figshare.35233909) | DOI |
| OSF preregistration | [10.17605/OSF.IO/6XRCY](https://doi.org/10.17605/OSF.IO/6XRCY) | DOI |
| Zenodo (QuantGuard) | [10.5281/zenodo.24766430](https://doi.org/10.5281/zenodo.24766430) | DOI |
| Zenodo (QuantPlan) | [10.5281/zenodo.24856394](https://doi.org/10.5281/zenodo.24856394) | DOI |
| PyPI | [chronocert](https://pypi.org/project/chronocert/) | Package |
| ORCID | [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029) | ORCID |

---

## Author

**Samir Baladi**, Interdisciplinary AI Researcher, Ronin Institute / Rite of Renaissance

| | |
|---|---|
| Email | gitdeeper@gmail.com |
| ORCID | [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029) |
| Website (primary) | [gitdeeper16.github.io/ChronoCert](https://gitdeeper16.github.io/ChronoCert/) |
| Website (backup) | [chronocert.netlify.app](https://chronocert.netlify.app/) |
| Mirrors | [GitHub](https://github.com/gitdeeper16/ChronoCert) · [GitLab](https://gitlab.com/gitdeeper16/ChronoCert) · [Gitea](https://gitea.com/gitdeeper16/ChronoCert) · [Codeberg](https://codeberg.org/gitdeeper16/ChronoCert) · [Bitbucket](https://bitbucket.org/gitdeeper16/ChronoCert) |

---

## License

MIT. See [LICENSE](LICENSE).

---

<div align="center">

**ChronoCert v0.1.0**: quantum-risk audit for PKI.

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance

DOI: 10.5281/zenodo.24852108 · Figshare: 10.6084/m9.figshare.35233909 · OSF: 10.17605/OSF.IO/6XRCY · PyPI: chronocert · ORCID: 0009-0003-8903-0029

</div>
