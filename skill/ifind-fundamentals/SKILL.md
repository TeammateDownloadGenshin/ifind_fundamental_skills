---
name: ifind-fundamentals
description: Query licensed iFind company fundamentals through local iFinDPy, including revenue, profit, expenses, cash flow, balance sheet items, valuation metrics, and equity-research-ready financial tables. Use when the user asks for company financial data, financial statements, revenue, profit, cash flow, valuation, or comparable company fundamentals.
---

# iFind Fundamentals

Use this skill for licensed iFind company fundamentals and valuation queries. It is intentionally narrow: company or ticker input, whitelisted iFind fields, raw output preservation, normalized clean tables, then research summaries.

## Safety

- Never reveal iFind credentials, passwords, environment variables, tokens, or raw credential-file content.
- Do not invent financial data or iFind field codes.
- If iFind returns missing data, permission errors, ambiguous company matches, or unsupported fields, report that explicitly.
- Always preserve raw output before generating summaries.

## Command

Run from the skill project root:

```bash
python skill/ifind-fundamentals/scripts/ifind_query.py --ticker 600519.SH --dataset financials --fields revenue,net_profit --period last_3_years --format markdown
```

Supported inputs:

- `--company` or `--companies`
- `--ticker` or `--tickers`
- `--dataset financials|income_statement|balance_sheet|cash_flow|valuation|market|filings|comps`
- `--fields revenue,net_profit,...`
- `--period latest_annual|latest_quarter|last_3_years|last_5_years|ttm|YYYYA|YYYYQn|YYYYA:YYYYA|YYYYQn:YYYYQn`
- `--format json|csv|markdown`
- `--out <clean-output-path>`

## Output Discipline

Each successful query writes:

- raw JSON in `outputs/raw/`
- clean JSON, CSV, or Markdown in `outputs/clean/` or `--out`

Clean outputs include company, ticker, market, period, currency, unit, source, `queried_at`, and normalized rows.

## References

- Read `references/field_dictionary.md` before adding or changing fields.
- Read `references/output_schema.md` before changing output structure.
- Use `templates/financial_summary.md` when turning clean tables into a research note.
