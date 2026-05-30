"""CLI entrypoint for Nasdaq Top 50 research memo generation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.collector import collect_research_data
from src.constants import SUPPORTED_TICKERS
from src.memo import write_outputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an informational Nasdaq research memo.")
    parser.add_argument("ticker", nargs="?", help="One ticker from the fixed MVP whitelist.")
    parser.add_argument("--output-dir", default="outputs", help="Directory for Markdown and JSON artifacts.")
    parser.add_argument("--list", action="store_true", help="List supported tickers and exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.list:
        print("\n".join(SUPPORTED_TICKERS))
        return 0
    if not args.ticker:
        parser.error("ticker is required unless --list is used")

    try:
        data = collect_research_data(args.ticker)
        report_path, json_path = write_outputs(data, Path(args.output_dir))
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"wrote {report_path}")
    print(f"wrote {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

