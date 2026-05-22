# Output Schema

Every query writes raw output first, then clean output.

## Raw JSON

```json
{
  "query_id": "20260521_103000_600519SH_financials_last_3_years",
  "source": "iFind",
  "queried_at": "2026-05-21T10:30:00-07:00",
  "input": {
    "company": "贵州茅台",
    "ticker": "600519.SH",
    "dataset": "financials",
    "period": "last_3_years",
    "fields": ["revenue", "net_profit"]
  },
  "resolver": {
    "input": "600519.SH",
    "ticker": "600519.SH",
    "company_name": "600519.SH",
    "confidence": "high",
    "source": "direct_ticker"
  },
  "warnings": [],
  "raw_ifind_response": []
}
```

## Clean JSON

```json
{
  "company_name": "贵州茅台",
  "ticker": "600519.SH",
  "market": "A-share",
  "dataset": "financials",
  "period": "last_3_years",
  "currency": "CNY",
  "unit": "raw",
  "source": "iFind",
  "queried_at": "2026-05-21T10:30:00-07:00",
  "fields": ["revenue", "net_profit"],
  "warnings": [],
  "rows": [
    {"period": "2023A", "revenue": 0, "net_profit": 0}
  ]
}
```

Markdown and CSV outputs must preserve the same metadata columns.
