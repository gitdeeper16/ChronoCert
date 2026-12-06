"""ChronoCert CLI: scan, chain, report."""

from __future__ import annotations

import argparse
import json
import sys

from chronocert import __version__, __doi__
from chronocert.chain import scan_chain
from chronocert.classifier import classify_chain
from chronocert.scanner import scan_host


def _print_json(obj: dict) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_scan(args: argparse.Namespace) -> int:
    """Scan a single host (leaf only)."""
    info = scan_host(args.hostname, port=args.port, timeout=args.timeout)
    _print_json(info.to_dict())
    return 0


def cmd_chain(args: argparse.Namespace) -> int:
    """Scan the full chain + Mosca + risk."""
    chain = scan_chain(args.hostname, port=args.port, timeout=args.timeout)
    risk = classify_chain(chain, sector=args.sector, Z=args.z)
    _print_json({
        "chain": chain.to_dict(),
        "risk": risk.to_dict(),
    })
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    """Scan multiple hosts and rank by urgency."""
    from chronocert.classifier import rank_chains

    hostnames = args.hostnames
    if not hostnames:
        print("Error: at least one hostname is required", file=sys.stderr)
        return 1

    risks = []
    for h in hostnames:
        try:
            chain = scan_chain(h, port=args.port, timeout=args.timeout)
            risk = classify_chain(chain, sector=args.sector, Z=args.z)
            risks.append(risk)
            print(f"✅ {h}: {risk.risk.value} (rank {risk.rank})", file=sys.stderr)
        except Exception as e:
            print(f"❌ {h}: {e}", file=sys.stderr)

    ranked = rank_chains(risks)
    _print_json([r.to_dict() for r in ranked])
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    """Print version + DOI + citation."""
    print(f"chronocert {__version__}")
    print(f"DOI: {__doi__}")
    print(f"URL: https://doi.org/{__doi__}")
    print("Citation: Baladi, S. (2026). ChronoCert. Zenodo.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chronocert",
        description="Measure the quantum exposure of live TLS certificate chains.",
    )
    parser.add_argument("--version", action="version", version=f"chronocert {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    # scan
    p_scan = sub.add_parser("scan", help="Scan leaf certificate only")
    p_scan.add_argument("hostname")
    p_scan.add_argument("--port", type=int, default=443)
    p_scan.add_argument("--timeout", type=float, default=10.0)
    p_scan.set_defaults(func=cmd_scan)

    # chain
    p_chain = sub.add_parser("chain", help="Full chain + Mosca + risk")
    p_chain.add_argument("hostname")
    p_chain.add_argument("--port", type=int, default=443)
    p_chain.add_argument("--timeout", type=float, default=10.0)
    p_chain.add_argument("--sector", default="generic")
    p_chain.add_argument("--z", type=float, default=8.0, help="CRQC horizon (years)")
    p_chain.set_defaults(func=cmd_chain)

    # report
    p_report = sub.add_parser("report", help="Scan multiple hosts, rank by urgency")
    p_report.add_argument("hostnames", nargs="+")
    p_report.add_argument("--port", type=int, default=443)
    p_report.add_argument("--timeout", type=float, default=10.0)
    p_report.add_argument("--sector", default="generic")
    p_report.add_argument("--z", type=float, default=8.0)
    p_report.set_defaults(func=cmd_report)

    # info
    p_info = sub.add_parser("info", help="Print version, DOI, citation")
    p_info.set_defaults(func=cmd_info)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
