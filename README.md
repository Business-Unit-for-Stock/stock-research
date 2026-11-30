# A 股研究平台 MVP

这是 `Business-Unit-for-Stock` 的自有研究核心。组织优先复用已有开源能力，
由本仓库的 Workflow 调用组织 Fork，再由自有代码完成数据标准化、质量校验、
版本记录和研究分析：

```text
上游开源仓库 -> 组织 Fork -> Workflow 调用 -> 原始数据归档
                                      -> 标准化与质量校验 -> 方向/因子分析 -> 回测验证
```

当前版本提供：

- 统一证券代码与日线数据契约；
- OHLCV、重复数据和前收盘价校验；
- 动量、均线偏离等基础因子；
- 截面 Top-N 等权组合；
- 信号在收盘产生、下一交易日开盘执行，避免同日未来函数；
- 100 股一手、T+1、停牌、涨跌停、佣金、过户费和卖出印花税；
- 净值、回撤、波动率、夏普率、换手和交易流水；
- 完整的离线样例及标准库单元测试。
- 调用组织 AKShare/yfinance Fork 的免费数据 Workflow，结果以 Artifact 保存。
- 以 QMT `xtdata` 为首选行情源进行分析，QMT 不可用时可审计地回退公共数据；另有默认 dry-run 的 QMT 模拟盘适配层，需 Windows 自托管 Runner 和人工审批，见 [QMT 运行说明](docs/qmt.md)。
- `QMT-first market analysis` Workflow 在 QMT Windows 自托管 Runner 上执行行情、因子和回测，结果 Artifact 会记录实际数据来源。
- 可接入私有 Obsidian 行业知识库，导出行业/企业结构化上下文，见 [行业知识库接入](docs/industry-integration.md)。
- 维护 GitHub starred 金融资源目录，按业务相关性优先、六个月无有效维护则仅供研究参考的规则管理候选能力，见 [金融资源目录](config/finance-resources.json)。

外部能力的职责、许可证和接入方式见
[复用仓库清单](docs/reused-repositories.md)。第三方仓库不直接决定研究结论，
所有输入必须先经过本仓库的数据契约与质量检查。

## 金融垂类资源与信息收集

金融信息单独归属于 `Business-Unit-for-Stock`，不直接混入节能或 AI 行业监测。
资源目录来自用户 GitHub starred 快照（26 个直接金融资源、2 个相邻资源），
但 starred、star 数量和项目活跃度都不等于生产准入。
当前采用以下门槛：业务相关性优先；最近 183 天没有有效维护的项目只能作为研究参考；
生产数据还必须经过许可证、来源稳定性、点时数据和本仓库数据契约检查。

金融垂类按数据和研究职责拆分为行情与 ETF、交易所及监管披露、上市公司公告与财报、
宏观官方数据、行业与公司映射、风险事件、量化研究和研究型 AI。第三方项目只提供候选
适配器或方法参考，所有最终输出由本仓库统一标准化、留痕和质量校验。金融信息源登记见
[金融信息源清单](config/finance-information-sources.json)。当前已审核的生产适配器是
AKShare、Baostock 和 yfinance；网页源必须先完成 robots、访问范围、日期证据、授权和数据
再分发审查，TradingView 等候选源不能直接进入生产。

历史企业盈利榜单研究见[《财富》中国500强最赚钱公司历史数据](docs/fortune-china-500-profit-rankings.md)；
榜单年份、利润所属财年、币种和企业范围须分别记录，不能直接混合比较。

## 快速开始

```powershell
cd D:\project\codex\stock-research
python -m pip install -e .
stock-research --bars examples/data/sample_bars.csv --lookback 3 --top-n 1
```

不安装项目也可以运行：

```powershell
$env:PYTHONPATH = "src"
python -m stock_research.cli --bars examples/data/sample_bars.csv --lookback 3 --top-n 1
```

结果默认写入 `outputs/`：

- `equity_curve.csv`：每日净值、现金、持仓市值、费用和换手；
- `trades.csv`：成交记录；
- `signals.csv`：因子值及目标权重；
- `summary.json`：回测指标。

运行测试：

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

## 免费数据

GitHub Actions 中的 `Free market data snapshot` 会在工作日北京时间 18:30 自动运行，也支持手动指定日期、数据源和复权方式。默认调用 AKShare、Baostock 与 yfinance，单个来源失败不会丢失其他来源的结果；股票与 ETF 使用独立观察池和归档目录。

数据不会自动提交到 Git 历史，而是作为保留 30 天的 Workflow Artifact 下载。配置和授权边界见 [免费数据获取说明](docs/free-data.md)。

## 外部研究与市场信息

市场研究、宏观与估值、投资者持仓以及公开财经信息可作为研究参考，见 [外部研究与市场信息资源](docs/external-research-links.md)。
这些链接用于补充研究和信息核对，不构成投资建议，也不替代本仓库的数据契约和回测逻辑。

## 方向数据

`Direction data snapshot` 复用组织的 `plate-rotation-skill` 与 AKShare Fork，生成原始
板块响应、接口完整响应的统一证据表，并将结果拆为“多源覆盖”和“多源强势”。本地
不做 Top-N 截断，但同花顺/开盘啦上游强榜当前只返回 Top10；系统不混合涨幅与强度分，
也不计算跨来源相对位置或产生买卖结论。详见[方向数据 Workflow](docs/direction-data.md)。
最新标准化结果可在[公开研究页面](https://business-unit-for-stock.github.io/stock-research/)
中筛选、检查和下载。

## 数据格式

最小输入字段如下：

| 字段 | 含义 |
|---|---|
| `date` | 交易日期 |
| `symbol` | 股票代码，如 `600519` 或 `600519.XSHG` |
| `open/high/low/close` | 不复权或同一复权口径的 OHLC |
| `volume` | 成交量，停牌可为 0 |
| `prev_close` | 前收盘价；缺失时按股票自动推导 |
| `suspended` | 是否停牌，可选 |
| `st` | 是否 ST，可选 |
| `limit_up/limit_down` | 交易所公布的涨跌停价格，可选且优先于推导值 |

生产研究必须保证价格、财务数据、成分股和股票状态均为 point-in-time 数据。详细约束见 [数据契约](docs/data-contract.md)。

## 设计边界

这是研究 MVP，不连接券商、不承诺实盘成交，也不构成投资建议。新股无涨跌幅阶段、集合竞价、分红配股、可转债、融资融券和逐笔撮合尚未实现，不能把当前结果直接当作实盘收益。

整体架构及后续拆仓方案见 [架构说明](docs/architecture.md)、[组织治理方案](docs/organization-plan.md) 和 [路线图](docs/roadmap.md)。
结果仓库拆分和 Artifact 归档建议见 [结果仓库与数据归档](docs/results-repository.md)。
