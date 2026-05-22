"""Period parsing for iFind fundamentals queries."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .errors import QueryError


@dataclass(frozen=True)
class PeriodSpec:
    raw: str
    periods: list[str]
    latest: bool = False
    report_type: str = "annual"


def parse_period(value: str, today: date | None = None) -> PeriodSpec:
    raw = value.strip()
    normalized = raw.lower()
    today = today or date.today()
    current_year = today.year

    if normalized == "latest_annual":
        return PeriodSpec(raw=raw, periods=[f"{current_year - 1}A"], latest=True, report_type="annual")
    if normalized == "latest_quarter":
        return PeriodSpec(raw=raw, periods=["latest_quarter"], latest=True, report_type="quarter")
    if normalized == "last_3_years":
        return PeriodSpec(raw=raw, periods=_annual_range(current_year - 3, current_year - 1))
    if normalized == "last_5_years":
        return PeriodSpec(raw=raw, periods=_annual_range(current_year - 5, current_year - 1))
    if normalized == "ttm":
        return PeriodSpec(raw=raw, periods=["TTM"], report_type="ttm")

    if ":" in raw:
        start, end = raw.split(":", 1)
        if _is_annual(start) and _is_annual(end):
            start_year = int(start[:-1])
            end_year = int(end[:-1])
            if end_year < start_year:
                raise QueryError(f"Invalid period range '{raw}': end is before start.")
            return PeriodSpec(raw=raw, periods=_annual_range(start_year, end_year))
        if _is_quarter(start) and _is_quarter(end):
            return PeriodSpec(raw=raw, periods=_quarter_range(start.upper(), end.upper()), report_type="quarter")

    if _is_annual(raw):
        return PeriodSpec(raw=raw, periods=[raw.upper()])
    if _is_quarter(raw):
        return PeriodSpec(raw=raw, periods=[raw.upper()], report_type="quarter")

    raise QueryError(
        "Unsupported period. Use latest_annual, latest_quarter, last_3_years, "
        "last_5_years, ttm, YYYYA, YYYYQn, YYYYA:YYYYA, or YYYYQn:YYYYQn."
    )


def period_to_ifind_param(period: str) -> str:
    """Build conservative iFind basic-data params for one report period."""

    if period.endswith("A") and period[:-1].isdigit():
        return f"{period[:-1]}-12-31"
    if _is_quarter(period):
        year = period[:4]
        quarter = period[-1]
        end_date = {
            "1": "03-31",
            "2": "06-30",
            "3": "09-30",
            "4": "12-31",
        }[quarter]
        return f"{year}-{end_date}"
    if period == "TTM":
        return "TTM"
    return period


def _annual_range(start_year: int, end_year: int) -> list[str]:
    return [f"{year}A" for year in range(start_year, end_year + 1)]


def _is_annual(value: str) -> bool:
    return len(value) == 5 and value[:4].isdigit() and value[-1].upper() == "A"


def _is_quarter(value: str) -> bool:
    value = value.upper()
    return len(value) == 6 and value[:4].isdigit() and value[4] == "Q" and value[5] in "1234"


def _quarter_range(start: str, end: str) -> list[str]:
    start_year, start_quarter = int(start[:4]), int(start[-1])
    end_year, end_quarter = int(end[:4]), int(end[-1])
    if (end_year, end_quarter) < (start_year, start_quarter):
        raise QueryError(f"Invalid period range '{start}:{end}': end is before start.")

    periods = []
    year, quarter = start_year, start_quarter
    while (year, quarter) <= (end_year, end_quarter):
        periods.append(f"{year}Q{quarter}")
        quarter += 1
        if quarter == 5:
            year += 1
            quarter = 1
    return periods
