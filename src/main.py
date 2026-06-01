"""CLI entrypoint for Nasdaq research memo generation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.collector import collect_research_data
from src.memo import write_outputs
from src.universe import load_nasdaq_tickers


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an analyst-style Nasdaq research memo.")
    parser.add_argument("ticker", nargs="?", help="One ticker from the current Nasdaq-listed universe.")
    parser.add_argument("--output-dir", default="outputs", help="Directory for Markdown and JSON artifacts.")
    parser.add_argument("--list", action="store_true", help="List current Nasdaq-listed tickers and exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.list:
            print("\n".join(sorted(load_nasdaq_tickers())))
            return 0
        if not args.ticker:
            parser.error("ticker is required unless --list is used")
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

