"""Whitelisted iFind fundamentals fields."""

from __future__ import annotations

from dataclasses import dataclass

from .errors import FieldNotMappedError, QueryError


@dataclass(frozen=True)
class FieldSpec:
    name: str
    label_en: str
    label_zh: str
    ifind_field: str | None
    statement: str
    unit: str
    dataset: str
    query_kind: str


FIELD_MAP: dict[str, FieldSpec] = {
    "revenue": FieldSpec(
        "revenue",
        "Revenue",
        "营业收入",
        "ths_or_stock",
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "gross_profit": FieldSpec(
        "gross_profit",
        "Gross profit",
        "毛利润",
        None,
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "operating_profit": FieldSpec(
        "operating_profit",
        "Operating profit",
        "营业利润",
        None,
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "net_profit": FieldSpec(
        "net_profit",
        "Net profit",
        "净利润",
        "ths_np_stock",
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "rd_expense": FieldSpec(
        "rd_expense",
        "R&D expense",
        "研发费用",
        None,
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "selling_expense": FieldSpec(
        "selling_expense",
        "Selling expense",
        "销售费用",
        None,
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "admin_expense": FieldSpec(
        "admin_expense",
        "Administrative expense",
        "管理费用",
        None,
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "finance_expense": FieldSpec(
        "finance_expense",
        "Finance expense",
        "财务费用",
        None,
        "income_statement",
        "CNY",
        "financials",
        "basic",
    ),
    "operating_cash_flow": FieldSpec(
        "operating_cash_flow",
        "Operating cash flow",
        "经营活动现金流",
        None,
        "cash_flow",
        "CNY",
        "financials",
        "basic",
    ),
    "free_cash_flow": FieldSpec(
        "free_cash_flow",
        "Free cash flow",
        "自由现金流",
        None,
        "cash_flow",
        "CNY",
        "financials",
        "basic",
    ),
    "cash": FieldSpec(
        "cash",
        "Cash and equivalents",
        "货币资金",
        None,
        "balance_sheet",
        "CNY",
        "financials",
        "basic",
    ),
    "debt": FieldSpec(
        "debt",
        "Debt",
        "有息负债",
        None,
        "balance_sheet",
        "CNY",
        "financials",
        "basic",
    ),
    "total_assets": FieldSpec(
        "total_assets",
        "Total assets",
        "总资产",
        None,
        "balance_sheet",
        "CNY",
        "financials",
        "basic",
    ),
    "total_liabilities": FieldSpec(
        "total_liabilities",
        "Total liabilities",
        "总负债",
        None,
        "balance_sheet",
        "CNY",
        "financials",
        "basic",
    ),
    "market_cap": FieldSpec(
        "market_cap",
        "Market capitalization",
        "总市值",
        "ths_market_value_stock",
        "valuation",
        "CNY",
        "valuation",
        "basic",
    ),
    "pe_ttm": FieldSpec(
        "pe_ttm",
        "PE TTM",
        "市盈率TTM",
        "ths_pe_ttm_stock",
        "valuation",
        "x",
        "valuation",
        "basic",
    ),
    "pb": FieldSpec(
        "pb",
        "PB",
        "市净率",
        "ths_pb_stock",
        "valuation",
        "x",
        "valuation",
        "basic",
    ),
    "ps_ttm": FieldSpec(
        "ps_ttm",
        "PS TTM",
        "市销率TTM",
        None,
        "valuation",
        "x",
        "valuation",
        "basic",
    ),
}


DATASET_ALIASES = {
    "financials": {"financials", "income_statement", "balance_sheet", "cash_flow", "comps"},
    "valuation": {"valuation", "comps"},
}


SUPPORTED_DATASETS = {
    "financials",
    "income_statement",
    "balance_sheet",
    "cash_flow",
    "valuation",
    "market",
    "filings",
    "comps",
}


def validate_dataset(dataset: str) -> str:
    normalized = dataset.strip().lower()
    if normalized not in SUPPORTED_DATASETS:
        supported = ", ".join(sorted(SUPPORTED_DATASETS))
        raise QueryError(f"Unsupported dataset '{dataset}'. Supported datasets: {supported}.")
    return normalized


def validate_fields(fields: list[str], dataset: str) -> list[str]:
    normalized_dataset = validate_dataset(dataset)
    unknown = [field for field in fields if field not in FIELD_MAP]
    if unknown:
        supported = ", ".join(sorted(FIELD_MAP))
        raise QueryError(
            f"Unknown field(s): {', '.join(unknown)}. Whitelisted fields: {supported}."
        )

    incompatible: list[str] = []
    for field in fields:
        spec = FIELD_MAP[field]
        allowed = DATASET_ALIASES.get(spec.dataset, {spec.dataset})
        if normalized_dataset not in allowed:
            incompatible.append(field)

    if incompatible:
        raise QueryError(
            f"Field(s) not compatible with dataset '{dataset}': {', '.join(incompatible)}."
        )
    return fields


def get_field_specs(fields: list[str], require_mapped: bool = True) -> list[FieldSpec]:
    specs = [FIELD_MAP[field] for field in fields]
    if require_mapped:
        unmapped = [spec.name for spec in specs if not spec.ifind_field]
        if unmapped:
            raise FieldNotMappedError(
                "These fields are whitelisted but still need confirmed iFind field codes: "
                + ", ".join(unmapped)
            )
    return specs
