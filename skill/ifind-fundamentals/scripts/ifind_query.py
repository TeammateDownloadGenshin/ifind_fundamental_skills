#!/usr/bin/env python
"""CLI entrypoint for the iFind Fundamentals Codex Skill."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ifind_fundamentals.errors import IFindFundamentalsError
from ifind_fundamentals.query import run_query


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    companies = _split_arg(args.companies) or ([args.company] if args.company else [])
    tickers = _split_arg(args.tickers) or ([args.ticker] if args.ticker else [])
    fields = _split_arg(args.fields)
    out = Path(args.out) if args.out else None

    try:
        result = run_query(
            companies=companies,
            tickers=tickers,
            dataset=args.dataset,
            fields=fields,
            period=args.period,
            output_format=args.format,
            out=out,
        )
    except IFindFundamentalsError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print("Raw outputs:")
    for path in result["raw_paths"]:
        print(f"- {path}")
    print("Clean outputs:")
    for path in result["clean_paths"]:
        print(f"- {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Query licensed iFind company fundamentals through local iFinDPy."
    )
    company_group = parser.add_argument_group("company inputs")
    company_group.add_argument("--company", help="Single company name or ticker-like input.")
    company_group.add_argument("--companies", help="Comma-separated company names.")
    company_group.add_argument("--ticker", help="Single ticker, e.g. 600519.SH.")
    company_group.add_argument("--tickers", help="Comma-separated tickers.")
    parser.add_argument(
        "--dataset",
        required=True,
        choices=[
            "financials",
            "income_statement",
            "balance_sheet",
            "cash_flow",
            "valuation",
            "market",
            "filings",
            "comps",
        ],
    )
    parser.add_argument("--fields", required=True, help="Comma-separated whitelisted fields.")
    parser.add_argument(
        "--period",
        required=True,
        help="latest_annual, latest_quarter, last_3_years, last_5_years, ttm, YYYYA, or YYYYA:YYYYA.",
    )
    parser.add_argument("--format", choices=["json", "csv", "markdown"], default="json")
    parser.add_argument("--out", help="Clean output path. Raw output is always written to outputs/raw.")
    return parser


def _split_arg(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


if __name__ == "__main__":
    raise SystemExit(main())
