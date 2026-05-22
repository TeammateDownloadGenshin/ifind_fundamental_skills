"""High-level query orchestration."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Protocol

import pandas as pd

from .auth import project_root
from .client import IFindClient
from .errors import FieldNotMappedError
from .exporters import write_clean, write_json
from .fields import get_field_specs, validate_fields
from .periods import PeriodSpec, parse_period, period_to_ifind_param
from .resolver import ResolvedCompany, resolve_security
from .schema import build_clean_payload, build_raw_payload, iso_now


class FundamentalsClient(Protocol):
    def query_basic_data(
        self, tickers: list[str], fields: list[str], params: str
    ) -> pd.DataFrame:
        ...


def run_query(
    companies: list[str],
    tickers: list[str],
    dataset: str,
    fields: list[str],
    period: str,
    output_format: str,
    out: Path | None = None,
    client: FundamentalsClient | None = None,
) -> dict[str, Path | list[dict[str, str]]]:
    if output_format not in {"json", "csv", "markdown"}:
        raise ValueError("output_format must be json, csv, or markdown.")

    validate_fields(fields, dataset)
    field_specs = get_field_specs(fields, require_mapped=False)
    unmapped_fields = [spec.name for spec in field_specs if not spec.ifind_field]
    mapped_fields = [spec.name for spec in field_specs if spec.ifind_field]
    if not mapped_fields:
        raise FieldNotMappedError(
            "None of the requested fields have confirmed iFind field codes yet: "
            + ", ".join(unmapped_fields)
        )
    warnings = []
    if unmapped_fields:
        warnings.append(
            "Fields requested but not queried because their iFind codes are not confirmed: "
            + ", ".join(unmapped_fields)
        )
    period_spec = parse_period(period)
    resolved = _resolve_many(companies, tickers)
    live_client = client or IFindClient()
    queried_at = iso_now()
    raw_paths: list[Path] = []
    clean_paths: list[Path] = []

    for company in resolved:
        raw_records, clean_rows = _query_company(live_client, company, field_specs, period_spec)
        query_id = _query_id(company.ticker, dataset, period_spec.raw, queried_at)
        raw_payload = build_raw_payload(
            query_id,
            company,
            dataset,
            period_spec.raw,
            fields,
            raw_records,
            queried_at,
            warnings,
        )
        clean_payload = build_clean_payload(
            company,
            dataset,
            period_spec.raw,
            fields,
            clean_rows,
            queried_at,
            warnings,
        )

        raw_path = _raw_output_path(query_id)
        clean_path = _clean_output_path(out, query_id, output_format, len(resolved) > 1)
        write_json(raw_path, raw_payload)
        write_clean(clean_path, clean_payload, output_format)
        raw_paths.append(raw_path)
        clean_paths.append(clean_path)

    return {
        "raw_paths": raw_paths,
        "clean_paths": clean_paths,
        "resolved": [asdict(item) for item in resolved],
    }


def _resolve_many(companies: list[str], tickers: list[str]) -> list[ResolvedCompany]:
    if companies and tickers and len(companies) != len(tickers):
        if len(companies) != 1:
            raise ValueError("When both companies and tickers are supplied, counts must match.")
    if tickers:
        return [
            resolve_security(
                company=companies[index] if index < len(companies) else None,
                ticker=ticker,
            )
            for index, ticker in enumerate(tickers)
        ]
    if companies:
        return [resolve_security(company=company) for company in companies]
    raise ValueError("Provide --company/--companies or --ticker/--tickers.")


def _query_company(
    client: FundamentalsClient,
    company: ResolvedCompany,
    field_specs,
    period_spec: PeriodSpec,
) -> tuple[list[dict], list[dict]]:
    ifind_fields = [spec.ifind_field for spec in field_specs if spec.ifind_field]
    clean_rows = []
    raw_records = []
    for period in period_spec.periods:
        params = period_to_ifind_param(period)
        frame = client.query_basic_data([company.ticker], ifind_fields, params)
        records = frame.to_dict(orient="records")
        raw_records.append({"period": period, "params": params, "records": records})
        clean_rows.extend(_normalize_basic_records(period, records, field_specs))
    return raw_records, clean_rows


def _normalize_basic_records(period: str, records: list[dict], field_specs) -> list[dict]:
    if not records:
        return [{"period": period}]

    rows = []
    for record in records:
        normalized = {"period": period}
        for spec in field_specs:
            value = _extract_value(record, spec.ifind_field)
            normalized[spec.name] = value
        rows.append(normalized)
    return rows


def _extract_value(record: dict, ifind_field: str | None):
    if not ifind_field:
        return None
    candidates = [
        ifind_field,
        ifind_field.upper(),
        ifind_field.lower(),
        ifind_field.replace("ths_", "").upper(),
    ]
    for key in candidates:
        if key in record:
            return record[key]
    for key, value in record.items():
        if str(key).lower() == ifind_field.lower():
            return value
    return None


def _query_id(ticker: str, dataset: str, period: str, queried_at: str) -> str:
    safe_time = queried_at[:19].replace("-", "").replace(":", "").replace("T", "_")
    safe_ticker = ticker.replace(".", "")
    safe_period = period.replace(":", "_")
    return f"{safe_time}_{safe_ticker}_{dataset}_{safe_period}"


def _raw_output_path(query_id: str) -> Path:
    return project_root() / "outputs" / "raw" / f"{query_id}.json"


def _clean_output_path(
    out: Path | None,
    query_id: str,
    output_format: str,
    multi: bool,
) -> Path:
    extension = {"json": "json", "csv": "csv", "markdown": "md"}[output_format]
    if not out:
        return project_root() / "outputs" / "clean" / f"{query_id}.{extension}"
    if multi:
        stem = out.stem
        suffix = out.suffix or f".{extension}"
        return out.with_name(f"{stem}_{query_id}{suffix}")
    return out
