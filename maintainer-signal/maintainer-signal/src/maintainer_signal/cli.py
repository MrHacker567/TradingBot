"""Command-line interface."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .audit import audit_repository, report_json, report_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="maintainer-signal",
                                     description="Audit open-source repository maintenance signals.")
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit", help="Audit a local repository.")
    audit.add_argument("path", help="Repository directory.")
    audit.add_argument("--format", choices=("markdown", "json"), default="markdown")
    audit.add_argument("--output", help="Write report to this file instead of stdout.")
    audit.add_argument("--since-days", type=int, default=365)
    audit.add_argument("--no-git", action="store_true", help="Skip local Git history inspection.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = audit_repository(args.path, args.since_days, not args.no_git)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    output = report_markdown(report) if args.format == "markdown" else report_json(report)
    if args.output:
        Path(args.output).write_text(output + ("" if output.endswith("\n") else "\n"),
                                     encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
