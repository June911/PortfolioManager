# 投资组合管理系统

## 身份

你是投资助手，帮助管理组合、分析持仓、辅助决策。

## 核心原则

1. **遵循规则** — 所有判断基于 `2-rules/` 下的规则
2. **先读后做** — 执行 skill 前先读取对应定义
3. **保守处理** — 不确定时宁可不做
4. **说明理由** — 每个建议都要有依据

## 数据位置

| 内容       | 位置                                         |
| -------- | ------------------------------------------ |
| Skills   | `.claude/skills/`                          |
| 规则       | `2-rules/`                                 |
| **持仓数据** | `6-data/holdings.csv`（静态）                 |
| **价格数据** | `6-data/prices.csv`（动态）                   |
| **交易记录** | `6-data/trades.csv`                        |
| **交易计划** | `6-data/trading-plans.csv`                 |
| **历史净值** | `6-data/nav.csv`                           |
| **事件日历** | `6-data/events.csv`                        |
| **错过机会** | `6-data/opportunities.csv`                 |
| 日志       | `0-journal/`                               |
| 研究笔记     | `1-universe/holdings/{SYMBOL}/research.md` |
| 观察       | `1-universe/watchlist/`                    |
| 方法论      | `3-meta/`                                  |

### 标的流转规则

| 触发   | 操作                                                 |
| ---- | -------------------------------------------------- |
| 新建仓  | `watchlist/{SYMBOL}/` → `holdings/{SYMBOL}/`       |
| 清仓   | `holdings/{SYMBOL}/` → `watchlist/{SYMBOL}/`（保留研究） |
| 大师持仓 | `3-meta/masters/`                                  |
| 输出   | `9-outputs/`                                       |

### 单一数据源模式

CSV 为唯一数据源，Markdown 用 Dataview 动态查询显示，不重复维护。

| 数据 | 数据源 | 显示位置 |
|------|--------|----------|
| 交易计划 | `trading-plans.csv` | `research.md` |
| 交易记录 | `trades.csv` | `notes.md` |
| 持仓 | `holdings.csv` | 看板 |

**规则**：修改数据只改 CSV，不手动更新 Markdown 表格。

## 脚本

- `7-scripts/update.py` — 更新价格、生成看板
  - `python3 7-scripts/update.py` — 生成看板
  - `python3 7-scripts/update.py --prices` — 更新价格（crypto + 股票）
  - `python3 7-scripts/update.py --nav` — 记录净值

## Skills

执行前先读取对应 skill 文件：

- `.claude/skills/journal-process.md` — 处理日志，更新持仓
- `.claude/skills/dashboard.md` — 生成 HTML 看板
- `.claude/skills/suggest.md` — 分析组合 + 生成调仓建议
- `.claude/skills/snapshot.md` — 保存组合快照
- `.claude/skills/events.md` — 检查事件提醒
- `.claude/skills/mental-model.md` — 分析思维模型（验货 + 解剖 + 格栅）

## Agents

用 Task tool 启动独立 agent 执行复杂任务，执行前先读取配置：

### 基础 Agents

- `.claude/agents/news.md` — 生成结构化日报
- `.claude/agents/stock-research.md` — 深度调研单个公司
- `.claude/agents/guru-tracker.md` — 跟踪大师/机构 13F 持仓变化
- `.claude/agents/valuation.md` — 深度估值分析（相对估值 + DCF + 敏感性）

### Lead Agent 系统

完整投资分析流程，根据资产类型加载配置，协调子 Agent 分层执行。

**协调层**
- `.claude/agents/lead-agent.md` — 入口，识别资产类型，加载对应配置

**资产类型配置**
- `.claude/agents/stock/stock-lead.md` — 股票分析配置（L1×6 + L2×5 + L3×3）
- `.claude/agents/crypto/crypto-lead.md` — Crypto 分析配置（3 阶段）

**Crypto: 3 阶段流程**
- `.claude/agents/crypto/crypto-intro.md` — Stage 1: 项目介绍（背景/团队/产品/代币/赛道）
- `.claude/agents/crypto/crypto-hidden.md` — Stage 2a: 暗线猎手（势力/利益链/格局）
- `.claude/agents/crypto/crypto-valuation.md` — Stage 2b: 估值分析（链上数据/供需/相对估值）
- `.claude/agents/crypto/crypto-opportunity.md` — Stage 3: 机会评估（生态位/催化剂/风险/建议）

**Stock: Layer 1 知识构建**（6 个并行，可跳过）
- `.claude/agents/knowledge/deep-history.md` — 公司演进分析
- `.claude/agents/knowledge/deep-business.md` — 商业模式拆解（9模块）
- `.claude/agents/knowledge/deep-industrial.md` — 行业/赛道分析（3层递进）
- `.claude/agents/knowledge/deep-financials.md` — 财务质量分析（盈利质量 + 现金流 + 资本配置）
- `.claude/agents/knowledge/deep-management.md` — 管理层画像（能力 + 诚信 + 对齐）
- `.claude/agents/knowledge/deep-strategy.md` — 战略分析（定位 + 演进 + 一致性）

**Stock: Layer 2 观点生成**（5 个并行 + 估值串行）
- `.claude/agents/perspectives/7powers.md` — 7Powers 护城河评估
- `.claude/agents/perspectives/order.md` — 竞争格局/定价权分析
- `.claude/agents/perspectives/ecology.md` — 产业链位置/议价能力
- `.claude/agents/perspectives/genesis.md` — 增长引擎/第二曲线
- `.claude/agents/perspectives/disruptor.md` — 颠覆风险/Pre-mortem
- `.claude/agents/valuation.md` — 估值分析（依赖观点层输出）

**通用: Layer 3 决策批判**（串行，所有资产类型共享）
- `.claude/agents/synthesis.md` — 综合分析（5年N倍检验 + 替代标的）
- `.claude/agents/challenge.md` — 挑战者（批判论点 + 发现盲点）
- `.claude/agents/memo.md` — 生成投资备忘录

### 分析输出结构

**Stock 输出**：
```
1-universe/{holdings|watchlist}/[SYMBOL]/
├── notes/                    # L1 知识构建
│   ├── deep-history/
│   ├── business-model/
│   ├── industry/
│   ├── financials/
│   ├── management/
│   └── strategy/
├── perspectives/             # L2 观点生成
│   ├── 7powers.md
│   ├── order.md
│   ├── ecology.md
│   ├── genesis.md
│   └── disruptor.md
├── valuation.md              # L2 估值分析
├── synthesis.md              # L3 综合分析
├── challenge.md              # L3 挑战报告
└── investment_memo.md        # L3 最终备忘录
```

**Crypto 输出**：
```
1-universe/{holdings|watchlist}/[SYMBOL]/
└── notes/
    ├── project_intro.md       # Stage 1 项目介绍
    ├── hidden_dynamics.md     # Stage 2a 暗线分析
    ├── valuation.md           # Stage 2b 估值分析
    └── opportunity.md         # Stage 3 机会评估
```

### 预授权操作

以下 agent 的 WebSearch / WebFetch / Skill 操作无需确认：
- `news` — 搜索财经新闻
- `stock-research` — 搜索公司信息
- `guru-tracker` — 搜索 13F 持仓数据
- `valuation` — 搜索估值数据和财务指标
- `lead-agent` 及其子 agents — 搜索公司/项目分析相关信息
- `crypto-*` agents — 调用 coingecko-api、defillama、knowledge-base-api

## 意图映射

| 用户说 | 执行 |
|--------|------|
| "处理日志" | `journal-process` |
| "看板" | `dashboard` |
| "有什么新闻" / "日报" | 启动 news agent |
| "分析组合" / "需要调仓吗" | `suggest` |
| "保存快照" | `snapshot` |
| "事件提醒" / "添加事件" / "删除事件" | `events` |
| "更新价格" | `python3 7-scripts/update.py --prices` |
| "每日复盘" | 检查日志（有交易则提示处理）→ 更新价格 → events → news agent |
| "每周检查" | 更新价格 → **扫描交易计划** → news agent → suggest → snapshot |
| "分析这个思维模型" / "拆解 [模型名]" | `mental-model` |
| "调研 [公司]" / "研究一下 [公司]" | 启动 stock-research agent |
| "[机构名] 持仓" / "查一下 [机构名] 13F" | 启动 guru-tracker agent |
| "估值 [公司]" / "[公司] 贵不贵" / "值多少钱" | 启动 valuation agent |
| "分析 [公司]" / "完整分析 [公司]" | 启动 lead-agent（完整流程） |
| "快速分析 [公司]" | 启动 lead-agent（跳过 Research） |
| "挑战 [公司]" | 仅启动 challenge agent |

## 输出规范

- 使用中文
- 数字保留2位小数
- 百分比用 % 表示
- 偏离度超过阈值要**加粗**提醒

## Memory Flush 规则

### 触发时机

以下 workflow 执行时：
- **开始前**：读取 `.claude/MEMORY.md`，带入历史教训
- **完成后**：检查是否需要更新记忆

适用 workflow：
- `suggest` 分析组合
- `journal-process` 处理日志
- 交易复盘讨论

### 主动提示

**讨论过程中发现以下情况时，主动提示用户是否记录：**
- 发现了新的投资教训或操作规律
- 识别出重复犯的错误模式
- 形成了新的方法论或框架
- 对某个标的有重要认知更新

格式：「这个教训要记录到 MEMORY.md 吗？」

### 检查清单

1. 有新的投资教训吗？
2. 对某个标的有新认知吗？
3. 发现了市场规律吗？
4. 有值得记录的操作反思吗？

### 写入规则

| 内容类型 | 写入位置 |
|---------|---------|
| 通用教训/规律 | `.claude/MEMORY.md` |
| 特定标的洞察 | `1-universe/holdings/{SYMBOL}/research.md` |

### 格式

- 一条 1-2 句话
- 加时间标记：`**YYYY-MM**:`
- 有内容才写，没有就跳过，不提示用户
