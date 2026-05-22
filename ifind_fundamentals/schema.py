"""Output schema helpers."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from .resolver import ResolvedCompany


@dataclass(frozen=True)
class QueryInput:
    company: str
    ticker: str
    dataset: str
    period: str
    fields: list[str]


def iso_now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def build_raw_payload(
    query_id: str,
    resolved: ResolvedCompany,
    dataset: str,
    period: str,
    fields: list[str],
    raw_records: list[dict[str, Any]],
    queried_at: str,
    warnings: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "query_id": query_id,
        "source": "iFind",
        "queried_at": queried_at,
        "input": asdict(QueryInput(resolved.company_name, resolved.ticker, dataset, period, fields)),
        "resolver": asdict(resolved),
        "warnings": warnings or [],
        "raw_ifind_response": raw_records,
    }


def build_clean_payload(
    resolved: ResolvedCompany,
    dataset: str,
    period: str,
    fields: list[str],
    rows: list[dict[str, Any]],
    queried_at: str,
    warnings: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "company_name": resolved.company_name,
        "ticker": resolved.ticker,
        "market": infer_market(resolved.ticker),
        "dataset": dataset,
        "period": period,
        "currency": infer_currency(resolved.ticker),
        "unit": "raw",
        "source": "iFind",
        "queried_at": queried_at,
        "fields": fields,
        "warnings": warnings or [],
        "rows": rows,
    }


def infer_market(ticker: str) -> str:
    suffix = ticker.rsplit(".", 1)[-1].upper()
    return {
        "SH": "A-share",
        "SZ": "A-share",
        "BJ": "A-share",
        "HK": "Hong Kong",
        "US": "US",
        "OF": "Fund",
    }.get(suffix, "Unknown")


def infer_currency(ticker: str) -> str:
    suffix = ticker.rsplit(".", 1)[-1].upper()
    return {"HK": "HKD", "US": "USD"}.get(suffix, "CNY")
