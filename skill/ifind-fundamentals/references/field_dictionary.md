# iFind Fundamentals Field Dictionary

Only fields listed here may be requested. Fields with `to_confirm` in the iFind code column are intentionally whitelisted but are not queried until the exact iFind indicator is confirmed from the licensed iFind manual. When requested together with confirmed fields, they appear as blank/null values and a warning is written to the raw and clean outputs.

| Field | Label | Statement | iFind code | Unit |
|---|---|---|---|---|
| revenue | 营业收入 | income_statement | `ths_or_stock` | CNY |
| gross_profit | 毛利润 | income_statement | `to_confirm` | CNY |
| operating_profit | 营业利润 | income_statement | `to_confirm` | CNY |
| net_profit | 净利润 | income_statement | `ths_np_stock` | CNY |
| rd_expense | 研发费用 | income_statement | `to_confirm` | CNY |
| selling_expense | 销售费用 | income_statement | `to_confirm` | CNY |
| admin_expense | 管理费用 | income_statement | `to_confirm` | CNY |
| finance_expense | 财务费用 | income_statement | `to_confirm` | CNY |
| operating_cash_flow | 经营活动现金流 | cash_flow | `to_confirm` | CNY |
| free_cash_flow | 自由现金流 | cash_flow | `to_confirm` | CNY |
| cash | 货币资金 | balance_sheet | `to_confirm` | CNY |
| debt | 有息负债 | balance_sheet | `to_confirm` | CNY |
| total_assets | 总资产 | balance_sheet | `to_confirm` | CNY |
| total_liabilities | 总负债 | balance_sheet | `to_confirm` | CNY |
| market_cap | 总市值 | valuation | `ths_market_value_stock` | CNY |
| pe_ttm | 市盈率TTM | valuation | `ths_pe_ttm_stock` | x |
| pb | 市净率 | valuation | `ths_pb_stock` | x |
| ps_ttm | 市销率TTM | valuation | `to_confirm` | x |

Do not guess `to_confirm` codes in user-facing work. Confirm them in iFind first, update this file and `ifind_fundamentals/fields.py`, then run tests.
