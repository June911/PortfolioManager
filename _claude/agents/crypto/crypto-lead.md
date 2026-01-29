# Crypto Lead Agent 配置

Crypto 分析专用配置，4 阶段串行流程。

## 基本信息

- **资产类型**: crypto
- **适用范围**: L1/L2、DeFi、基础设施、应用层
- **数据源**: 链上数据、官方文档、社区讨论、新闻

## 执行流程

```
┌─────────────────────────────────────────────────────────┐
│                  Crypto Lead Agent 流程                  │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │  Stage 1    │
                   │ crypto-intro│
                   │  项目介绍   │
                   └──────┬──────┘
                          │
            ┌─────────────┴─────────────┐
            │                           │
            ▼                           ▼
     ┌─────────────┐            ┌─────────────┐
     │  Stage 2a   │            │  Stage 2b   │
     │crypto-hidden│            │crypto-valuation│
     │  暗线猎手   │            │  估值分析   │
     └──────┬──────┘            └──────┬──────┘
            │                           │
            └─────────────┬─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │  Stage 3    │
                   │crypto-opportunity│
                   │  机会评估   │
                   └─────────────┘
```

## 4 阶段详解

### Stage 1: 项目介绍（串行）

| 项目 | 配置文件 | 输出 |
|------|----------|------|
| crypto-intro | `crypto-intro.md` | `notes/project_intro.md` |

**内容覆盖**：
- 项目背景
- 团队与融资
- 产品与技术
- 代币经济学
- 赛道与竞品

**执行**：
```
Task tool → crypto-intro agent
Input: [SYMBOL]
Output: notes/project_intro.md, notes/_intro_summary.md
```

---

### Stage 2a: 暗线猎手（与 2b 并行）

| 项目 | 配置文件 | 输出 |
|------|----------|------|
| crypto-hidden | `crypto-hidden.md` | `notes/hidden_dynamics.md` |

**内容覆盖**：
- 背后势力分析
- 利益链条拆解
- 格局演变视角
- 宏观锚点

**输入依赖**：`notes/project_intro.md`

---

### Stage 2b: 估值分析（与 2a 并行）

| 项目 | 配置文件 | 输出 |
|------|----------|------|
| crypto-valuation | `crypto-valuation.md` | `notes/valuation.md` |

**内容覆盖**：
- 链上数据分析
- 代币供需模型
- 相对估值对比
- 情景假设测算

**输入依赖**：`notes/project_intro.md`

---

### Stage 3: 机会评估（串行）

| 项目 | 配置文件 | 输出 |
|------|----------|------|
| crypto-opportunity | `crypto-opportunity.md` | `notes/opportunity.md` |

**内容覆盖**：
- 生态位分析
- 催化剂识别
- 风险清单
- 投资建议

**输入依赖**：
- `notes/project_intro.md`
- `notes/hidden_dynamics.md`
- `notes/valuation.md`

---

## 数据源集成

### 可用 Skills

| Skill | 用途 | 调用阶段 |
|-------|------|----------|
| `coingecko-api` | 价格、市值、交易量 | Stage 1, 2b |
| `defillama` | TVL、协议收入、收益率 | Stage 1, 2b |
| `knowledge-base-api` | 新闻、推文、TG 消息 | Stage 1, 2a |

### 搜索策略

各阶段 WebSearch 关键词已在各 Agent 配置中定义。

---

## 输出结构

```
1-universe/{holdings|watchlist}/[SYMBOL]/
└── notes/
    ├── project_intro.md       # Stage 1
    ├── _intro_summary.md      # Stage 1 (精简版)
    ├── hidden_dynamics.md     # Stage 2a
    ├── valuation.md           # Stage 2b
    └── opportunity.md         # Stage 3
```

---

## 进度汇报模板

```
[Stage 1/3] 项目介绍完成
  - 赛道: {赛道名}
  - 市值: ${X}M / FDV: ${X}M
  - TVL: ${X}M
  - 主要投资人: {VC列表}

[Stage 2/3] 暗线分析 + 估值分析完成（并行）
  - 暗线: 发现 {N} 个关键势力，利益对齐度 {X}/5
  - 估值: 相对同类 {高估/低估/合理}，空间 {X}%

[Stage 3/3] 机会评估完成
  - 综合评分: {X}/10
  - 建议: {买入/观望/回避}
  - 仓位: {X}%
  - 目标价: ${X} (空间 {X}%)
```

---

## 快速模式

### `--quick`

跳过 Stage 1，假设 `project_intro.md` 已存在。

适用场景：
- 项目介绍已有
- 只想更新估值
- 快速复盘

### `--valuation-only`

仅执行 Stage 2b 估值分析。

### `--opportunity-only`

仅执行 Stage 3 机会评估（需要前序文件存在）。

---

## 成本预估

| 模型 | Stage 1 | Stage 2 | Stage 3 | 总计 |
|------|---------|---------|---------|------|
| Opus | $2-3 | $2-3 | $1-2 | $5-8 |
| Sonnet | $0.8-1.2 | $0.8-1.2 | $0.4-0.8 | $2-3 |

---

## 与股票流程对比

| 维度 | Crypto | Stock |
|------|--------|-------|
| L1 知识模块 | 1 个综合 | 6 个并行 |
| L2 观点模块 | 2 个（暗线+估值）| 5 个 + 估值 |
| L3 决策模块 | 1 个综合 | 3 个（综合+挑战+备忘录）|
| 总阶段 | 3 阶段 | 6 步 |
| 特色 | 暗线猎手 | 管理层/战略分析 |
