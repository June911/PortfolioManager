# Stock Lead Agent 配置

股票分析专用配置，定义知识模块、观点模块、估值方法。

## 基本信息

- **资产类型**: stock
- **适用范围**: 美股、港股、A股
- **数据源**: SEC 文件、财报、新闻、分析师报告

## Layer 1: 知识构建（6 个并行）

| Agent | 配置文件 | 输出目录 | 核心问题 |
|-------|----------|----------|----------|
| Deep History | `../knowledge/deep-history.md` | `notes/deep-history/` | 公司怎么走到今天？关键转折点？ |
| Deep Business | `../knowledge/deep-business.md` | `notes/business-model/` | 怎么赚钱？能持续？能规模化？ |
| Deep Industrial | `../knowledge/deep-industrial.md` | `notes/industry/` | 赛道好不好？谁能赢？ |
| Deep Financials | `../knowledge/deep-financials.md` | `notes/financials/` | 财务健康？利润真实？钱用得好？ |
| Deep Management | `../knowledge/deep-management.md` | `notes/management/` | 管理层是谁？对齐？可信？ |
| Deep Strategy | `../knowledge/deep-strategy.md` | `notes/strategy/` | 战略是什么？逻辑通？能执行？ |

### 执行命令

```
Task tool → deep-history agent (并行)
Task tool → deep-business agent (并行)
Task tool → deep-industrial agent (并行)
Task tool → deep-financials agent (并行)
Task tool → deep-management agent (并行)
Task tool → deep-strategy agent (并行)
```

### 输出结构

每个模块输出：
- `{module}_analysis.md` — 完整分析
- `_summary.md` — 精简版（供下游使用）

---

## Layer 2: 观点生成（5 个并行）

| Agent | 配置文件 | 输出位置 | 分析框架 |
|-------|----------|----------|----------|
| 7Powers | `../perspectives/7powers.md` | `perspectives/7powers.md` | Hamilton Helmer 7 种竞争壁垒 |
| Order | `../perspectives/order.md` | `perspectives/order.md` | 竞争格局、定价权、市场份额 |
| Ecology | `../perspectives/ecology.md` | `perspectives/ecology.md` | 产业链位置、议价能力 |
| Genesis | `../perspectives/genesis.md` | `perspectives/genesis.md` | 增长引擎、第二曲线 |
| Disruptor | `../perspectives/disruptor.md` | `perspectives/disruptor.md` | 颠覆风险、Pre-mortem |

### 执行命令

```
Task tool → 7powers agent (并行)
Task tool → order agent (并行)
Task tool → ecology agent (并行)
Task tool → genesis agent (并行)
Task tool → disruptor agent (并行)
```

### 输入依赖

每个观点 Agent 读取：
- `notes/*/_summary.md` — L1 知识摘要
- `research.md` — 基础研究（如存在）

---

## Layer 2.5: 估值分析（串行）

| Agent | 配置文件 | 输出位置 |
|-------|----------|----------|
| Valuation | `../valuation.md` | `valuation.md` |

### 估值方法（股票专用）

1. **相对估值**
   - P/E、P/S、EV/EBITDA
   - 历史区间
   - 同业对比

2. **DCF 估值**
   - 自由现金流预测
   - WACC 计算
   - 终值估算

3. **敏感性分析**
   - 增速敏感性
   - 折现率敏感性

### 输入依赖

- `perspectives/*` — 所有观点分析
- `notes/financials/_summary.md` — 财务数据

---

## Layer 3: 决策批判（串行）

| Step | Agent | 配置文件 | 输出 |
|------|-------|----------|------|
| 4 | Synthesis | `../synthesis.md` | `synthesis.md` |
| 5 | Challenge | `../challenge.md` | `challenge.md` |
| 6 | Memo | `../memo.md` | `investment_memo.md` |

### Synthesis 特有内容（股票）

- 5 年 N 倍检验
- 替代标的比较
- 层级匹配检查

### Challenge 特有内容（股票）

- 估值假设挑战
- 增长假设挑战
- 管理层风险

---

## 输出文件清单

```
1-universe/{holdings|watchlist}/[SYMBOL]/
├── notes/                       # L1 知识构建 (6 模块)
│   ├── deep-history/
│   │   ├── evolution_analysis.md
│   │   └── _summary.md
│   ├── business-model/
│   │   ├── business_model.md
│   │   └── _summary.md
│   ├── industry/
│   │   ├── layer3_judgment.md
│   │   └── _summary.md
│   ├── financials/
│   │   ├── financial_analysis.md
│   │   └── _summary.md
│   ├── management/
│   │   ├── management_analysis.md
│   │   └── _summary.md
│   └── strategy/
│       ├── strategy_analysis.md
│       └── _summary.md
├── perspectives/                # L2 观点生成 (5 模块)
│   ├── 7powers.md
│   ├── order.md
│   ├── ecology.md
│   ├── genesis.md
│   └── disruptor.md
├── valuation.md                 # L2.5 估值
├── synthesis.md                 # L3 综合
├── challenge.md                 # L3 挑战
└── investment_memo.md           # L3 最终备忘录
```

---

## 进度汇报模板

```
[Step 1/6] 知识构建完成 (6 模块)
  - History: 识别 {N} 个关键转折点
  - Business: 商业模式 {描述}，毛利率 {X}%
  - Industry: 行业处于 {阶段}，CR3={X}%
  - Financials: 财务健康评分 {X}/5
  - Management: 管理层对齐度 {X}/5
  - Strategy: 战略清晰度 {X}/5
[Step 2/6] 5 个观点分析完成
  - 7Powers: 护城河评分 {X}/10
  - Order: 竞争格局 {描述}
  - Ecology: 产业链位置 {描述}
  - Genesis: 发现 {N} 个增长引擎
  - Disruptor: 识别 {N} 个颠覆风险
[Step 3/6] Valuation 完成 — 估值区间 ${X}-${Y} B
[Step 4/6] Synthesis 完成 — 综合评级 {rating}
[Step 5/6] Challenge 完成 — 发现 {N} 个盲点
[Step 6/6] Memo 生成完成
```

---

## 成本预估

| 模型 | L1 (6模块) | L2 (5模块) | L2.5+L3 | 总计 |
|------|------------|------------|---------|------|
| Opus | $4-6 | $2-4 | $2-4 | $8-15 |
| Sonnet | $1.5-2.5 | $0.8-1.5 | $0.8-1.5 | $3-6 |
