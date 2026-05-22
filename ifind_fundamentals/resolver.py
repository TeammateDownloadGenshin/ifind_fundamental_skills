"""Company and ticker resolution."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

from .auth import project_root
from .errors import ResolverError


TICKER_RE = re.compile(r"^[A-Za-z0-9]{1,6}\.(SH|SZ|HK|US|BJ|OF)$", re.IGNORECASE)


@dataclass(frozen=True)
class ResolvedCompany:
    input: str
    ticker: str
    company_name: str
    confidence: str
    source: str


def resolve_security(company: str | None = None, ticker: str | None = None) -> ResolvedCompany:
    if ticker:
        normalized = normalize_ticker(ticker)
        return ResolvedCompany(
            input=ticker,
            ticker=normalized,
            company_name=company or normalized,
            confidence="high",
            source="direct_ticker",
        )

    if not company:
        raise ResolverError("Provide either company or ticker.")

    if TICKER_RE.match(company.strip()):
        normalized = normalize_ticker(company)
        return ResolvedCompany(
            input=company,
            ticker=normalized,
            company_name=normalized,
            confidence="high",
            source="direct_ticker",
        )

    alias_match = _lookup_alias(company)
    if alias_match:
        return alias_match

    raise ResolverError(
        f"Could not resolve company '{company}' to a ticker. Provide --ticker or add "
        "the company to references/company_aliases.csv."
    )


def normalize_ticker(value: str) -> str:
    ticker = value.strip().upper()
    if not TICKER_RE.match(ticker):
        raise ResolverError(
            f"Ticker '{value}' is not in a supported format such as 600519.SH, 000001.SZ, 0700.HK, or AAPL.US."
        )
    return ticker


def _lookup_alias(company: str) -> ResolvedCompany | None:
    path = project_root() / "skill" / "ifind-fundamentals" / "references" / "company_aliases.csv"
    if not path.exists():
        return None

    target = company.strip().lower()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            aliases = [row.get("company_name", ""), row.get("ticker", "")]
            aliases.extend((row.get("aliases", "") or "").split("|"))
            if target in {item.strip().lower() for item in aliases if item.strip()}:
                ticker = normalize_ticker(row["ticker"])
                return ResolvedCompany(
                    input=company,
                    ticker=ticker,
                    company_name=row.get("company_name") or ticker,
                    confidence="high",
                    source="local_alias_table",
                )
    return None
