
ChronoCert Installation

Measuring quantum exposure of live TLS certificate chains

Version: 0.1.0
Repository: github.com/gitdeeper16/ChronoCert

---

System Requirements

· Python: 3.10 or newer
· OS: Linux, macOS, or Windows (WSL2)
· RAM: 1 GB (more for report --top 10000)
· Storage: 50 MB (more for cached data)

---

Installation

From PyPI (when published)

```bash
pip install chronocert
```

From source (development)

```bash
git clone https://github.com/gitdeeper16/ChronoCert.git
cd ChronoCert
pip install -e ".[dev,analysis]"
```

Docker

```bash
docker build -t chronocert .
docker run --rm chronocert scan example.com
```

---

Verification

```bash
chronocert --version
# chronocert 0.1.0

pytest tests/ -v
# 20 passed
```

---

Quick Check

```bash
chronocert scan example.com
# → hostname, key type, lifetime, remaining days
```

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
