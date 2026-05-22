# iFind Fundamentals Codex Skill

这是一个面向公司基本面研究的 Codex Skill，用本地 `iFinDPy` SDK 调取同花顺 iFind 的公司财务数据，并保存可审计的 raw / clean 输出。

项目定位不是替代完整金融终端，而是把自然语言财务研究需求转成稳定、可复查的公司基本面查询流程：

```text
公司名 / 股票代码
-> 字段白名单
-> iFind 查询
-> raw JSON 留痕
-> clean JSON / CSV / Markdown
-> 行研摘要或建模输入
```

## 目录结构

```text
ifind_fundamentals/                 # Python 核心包
skill/ifind-fundamentals/           # Codex Skill
  SKILL.md
  scripts/ifind_query.py            # CLI 入口
  references/field_dictionary.md    # 字段白名单
  references/output_schema.md       # 输出结构
  references/company_aliases.csv    # 本地公司名映射
  templates/financial_summary.md
tests/                              # 标准库 unittest 测试
```

## 安装依赖

建议使用能正常访问 iFind QuantAPI 的 Python 环境。

```powershell
python -m pip install iFinDAPI pandas python-dotenv
```

安装后导入名是 `iFinDPy`：

```powershell
python -c "import iFinDPy; print('ok')"
```

## 凭证配置

不要把账号密码提交到 GitHub。本仓库 `.gitignore` 已排除：

```text
user_name_password.txt
.env
.env.*
outputs/
```

本地可在项目根目录放 `user_name_password.txt`：

```text
IFIND_USERNAME=你的iFind账号
IFIND_PASSWORD=你的iFind密码
```

也可以使用环境变量：

```powershell
$env:IFIND_USERNAME="你的iFind账号"
$env:IFIND_PASSWORD="你的iFind密码"
```

## 使用示例

查询仙琚制药季度收入和归母净利润：

```powershell
python -B skill/ifind-fundamentals/scripts/ifind_query.py `
  --company 仙琚制药 `
  --dataset financials `
  --fields revenue,net_profit `
  --period 2018Q1:2026Q1 `
  --format json `
  --out outputs/clean/xianju_2018Q1_2026Q1_financials.json
```

查询贵州茅台年度财务数据：

```powershell
python -B skill/ifind-fundamentals/scripts/ifind_query.py `
  --ticker 600519.SH `
  --dataset financials `
  --fields revenue,net_profit `
  --period 2021A:2025A `
  --format markdown
```

## 支持的输入

- `--company` / `--companies`
- `--ticker` / `--tickers`
- `--dataset financials|income_statement|balance_sheet|cash_flow|valuation|market|filings|comps`
- `--fields revenue,net_profit,...`
- `--period latest_annual|latest_quarter|last_3_years|last_5_years|ttm|YYYYA|YYYYQn|YYYYA:YYYYA|YYYYQn:YYYYQn`
- `--format json|csv|markdown`
- `--out <clean-output-path>`

## 字段策略

只允许查询字段白名单中的字段。当前已确认可直接查询的字段包括：

| 字段 | 含义 | iFind 代码 |
|---|---|---|
| revenue | 营业收入 | `ths_or_stock` |
| net_profit | 净利润 | `ths_np_stock` |
| market_cap | 总市值 | `ths_market_value_stock` |
| pe_ttm | 市盈率 TTM | `ths_pe_ttm_stock` |
| pb | 市净率 | `ths_pb_stock` |

其他字段可能已在白名单中，但 iFind 指标代码仍需从授权指标手册确认。代码不会猜字段名；未确认字段会在输出中留空并写入 warning。

## 输出

每次成功查询都会先写 raw，再写 clean：

```text
outputs/raw/*.json
outputs/clean/*.json | *.csv | *.md
```

clean 输出包含：

- 公司名
- 股票代码
- 市场
- 查询周期
- 币种
- 单位
- 数据来源
- 查询时间
- 标准化数据行
- warning（如有）

## 测试

```powershell
python -B -m unittest discover -s tests -v
```

当前本地验证结果：

```text
Ran 16 tests
OK (skipped=1)
```

## 当前已知限制

- 本项目依赖本地 `iFinDPy` 和 iFind QuantAPI 权限。
- 若登录返回 `-9`，可用 `THS_GetErrorInfo(-9)` 查看，当前本地排查到含义是 `account lockout!账号锁定!`。
- 仙琚制药 groundtruth 已可从本地 Excel 底稿抽取，但 live iFind 查询需要账号解锁后才能对比。
- GitHub 上的 `10e9928a/ifind-data` 使用的本地 SDK 登录方式同样是 `THS_iFinDLogin(username, password)`，本项目沿用该方式并收窄到公司基本面场景。
