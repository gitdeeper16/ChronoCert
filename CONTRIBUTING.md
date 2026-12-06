# Contributing to ChronoCert

**Measuring quantum exposure of live TLS certificate chains**

---

## Code of Conduct

By participating, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

---

## Getting Started

1. Fork the repository.
2. Clone your fork:
   ```bash
   git clone https://github.com/gitdeeper16/ChronoCert.git
   cd ChronoCert
```

3. Install in editable mode:
   ```bash
   pip install -e ".[dev,analysis]"
   ```
4. Run the tests:
   ```bash
   pytest tests/ -v
   ```

---

Development Workflow

· Branch from main for every change.
· Tests must pass before opening a PR.
· Commits should be atomic and well-described.
· PRs should reference an issue when possible.

---

Contributing to the Analysis

The research questions (RQ1–RQ3) are open. If you want to contribute data:

· Tranco Top 10,000: place data/tranco/top-10000.csv (not committed).
· Sector labels: edit data/sectors.json.
· New sectors: add to src/chronocert/sectors.py and open a PR.

---

Reporting Bugs

Use the GitHub issue tracker. Include:

· Python version
· chronocert --version
· The full command
· Expected vs. actual output

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
