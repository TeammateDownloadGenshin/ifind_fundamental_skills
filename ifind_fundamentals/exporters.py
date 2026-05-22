"""Writers for raw and cleaned query outputs."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def write_json(path: Path, payload: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    return path


def write_csv(path: Path, payload: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = payload.get("rows", [])
    meta_fields = [
        "company_name",
        "ticker",
        "market",
        "dataset",
        "currency",
        "unit",
        "source",
        "queried_at",
    ]
    row_fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in row_fields:
                row_fields.append(key)
    fields = meta_fields + row_fields
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            combined = {field: payload.get(field) for field in meta_fields}
            combined.update(row)
            writer.writerow(combined)
    return path


def write_markdown(path: Path, payload: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_markdown(payload), encoding="utf-8")
    return path


def to_markdown(payload: dict[str, Any]) -> str:
    rows = payload.get("rows", [])
    if not rows:
        return _summary_header(payload) + "\n\nNo rows returned.\n"

    row_fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in row_fields:
                row_fields.append(key)

    columns = [
        "company_name",
        "ticker",
        "market",
        "currency",
        "unit",
        "source",
        "queried_at",
    ] + row_fields
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join("---" for _ in columns) + " |"
    lines = [_summary_header(payload), "", header, separator]
    warnings = payload.get("warnings") or []
    if warnings:
        lines = [_summary_header(payload), "", "Warnings:"] + [
            f"- {warning}" for warning in warnings
        ] + ["", header, separator]
    for row in rows:
        values = []
        for column in columns:
            value = row.get(column, payload.get(column, ""))
            values.append(_format_cell(value))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines) + "\n"


def write_clean(path: Path, payload: dict[str, Any], output_format: str) -> Path:
    if output_format == "json":
        return write_json(path, payload)
    if output_format == "csv":
        return write_csv(path, payload)
    if output_format == "markdown":
        return write_markdown(path, payload)
    raise ValueError(f"Unsupported output format: {output_format}")


def _summary_header(payload: dict[str, Any]) -> str:
    return (
        f"# iFind fundamentals query: {payload.get('company_name')} "
        f"({payload.get('ticker')})"
    )


def _format_cell(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    return text.replace("|", "\\|").replace("\n", " ")
