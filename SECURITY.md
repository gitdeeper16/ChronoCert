# Security Policy — ChronoCert

## Supported Versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅        |
| < 0.1   | ❌        |

## Reporting a Vulnerability

If you find a security vulnerability in ChronoCert, please report it privately.

**Do not open a public GitHub issue.**

Contact: **gitdeeper@gmail.com**

Please include:
- A clear description
- Steps to reproduce
- Affected version(s)
- Any suggested fix

We aim to respond within 7 days.

## Scope

ChronoCert performs **network connections** to arbitrary hosts (TLS). It does **not**:
- Collect or store personal data
- Execute untrusted code
- Persist any connection state

## Known limitations

- The scanner does not validate the certificate chain by default (it uses `CERT_NONE`). This is intentional: ChronoCert analyzes the chain, it does not trust it.
- `chronocert report --top 10000` will make 10,000 outbound TLS connections. Use responsibly and rate-limit.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
