---
name: journal-process
description: Parses trading entries from journal files and updates holdings. Use when saying "处理日志" or "同步交易".
---

# Processing Journal Entries

## Instructions

0. **读取 `.claude/MEMORY.md`**（强制，带入历史教训）
1. Read journal file (default: `0-journal/YYYY-MM-DD.md` for today)
2. Find `## 交易` section
3. Skip lines already marked with ✓
4. Parse each trade entry
5. Update `6-data/holdings.csv`
6. Append to `6-data/trades.csv`
7. Mark processed entries with ✓
8. **提取标的笔记**（见下方）
9. **提取机会识别**（见下方）

## Trade syntax

```
买入 {数量} {标的} @ {价格}，{备注}
卖出 {数量} {标的}，{备注}
加仓 {标的} {数量} @ {价格}
减仓 {标的} {数量}
```

## Example journal

```markdown
# 2026-01-25

## 交易
- 买入 0.1 BTC @ 95000，趁回调加仓
- 卖出 100 SOL，获利了结

## 观察
- ETH 在等 3000 支撑
```

## Validation

- If symbol not in holdings: ask whether to create or skip
- If selling more than owned: reject and warn

## Output format

```markdown
✓ 处理完成

| 标的 | 操作 | 变化 | 备注 |
|------|------|------|------|
| BTC | 买入 | 2.24 → 2.34 | 趁回调加仓 |
```

---

## 标的笔记提取

处理日志时，如果发现涉及特定标的的想法/观察，提取到该标的的 `notes.md`。

### 触发条件

日志中包含 `#标的` 标签时触发提取，如 `#NET`、`#BTC`。

标签格式：`#` + 大写标的代码（不区分大小写识别，但建议大写）

### 处理逻辑

1. 识别日志中提到的标的（symbol）
2. 检查标的位置：
   - 在 `holdings.csv` 中 → `1-universe/holdings/{SYMBOL}/notes.md`
   - 不在持仓中 → `1-universe/watchlist/{SYMBOL}/notes.md`
3. 如果目录/文件不存在，先创建
4. **更新时间线**（见下方）
5. 追加详细内容，格式：

```markdown
## YYYY-MM-DD

[提取的内容]
```

### 时间线维护

每个 `notes.md` 顶部维护一个 `## 时间线` section，记录关键事件的简要摘要。

#### 格式

```markdown
# {SYMBOL} 笔记

## 时间线

| 日期 | 事件 |
|------|------|
| 2027-11 | SpaceX 收购 EchoStar 频谱完成 |
| 2027 | 第二代蜂窝星链发布 |
| 2026-01-27 | SpaceX 提交 FCC 文件，披露星链计划 |

## 交易记录

| 日期 | 操作 | 备注 |
|------|------|------|
| 2026-01-21 | 建仓 12,100 股 | 换仓自 NET @$172 |

---

## 2026-01-27

[详细内容...]
```

#### 规则

**时间线**
- 关键事件 + 未来催化剂
- 按日期排列（未来在上 → 过去在下）
- 摘要控制在 30 字以内

**交易记录**
- 买卖操作独立记录
- 包含：日期、操作、备注

**记录**
- 详细内容按日期分 section，**最新在上**
- 保留原始表述

### 示例

日志内容：
```markdown
## 观察
- #NET 边缘计算故事有吸引力，但估值高
- #BTC 在 85k 有强支撑
```

处理后：
- `1-universe/watchlist/NET/notes.md`：
  - 时间线新增：`2026-01-27 | 边缘计算故事有吸引力，但估值高`
  - 详细内容追加
- `1-universe/holdings/BTC/notes.md`：
  - 时间线新增：`2026-01-27 | 85k 有强支撑`
  - 详细内容追加

### 注意

- 同一条内容不要重复提取（检查是否已存在）
- 保留原始表述，不要改写
- 只提取有实质内容的观察，忽略纯操作记录

---

## 交易计划提取

处理日志时，如果发现交易计划相关内容，更新 `6-data/trading-plans.csv`。

### 数据源

**唯一数据源**：`6-data/trading-plans.csv`

`research.md` 中不重复维护交易计划表格，只保留分析逻辑，引用 CSV。

### 触发条件

日志中出现以下模式时触发：
- 明确的价格触发计划：「$XX 加仓」「回调到 XX 买入」
- 条件触发计划：「折价 >15% 加仓」「PE < 20 买入」
- 建仓/清仓记录

### CSV 格式

```csv
symbol,trigger_price,direction,plan,position,triggered_date,executed,reason,created_date
HYPE,28,<,加仓,4%,,,,2026-01-28
SMT.L,11.19,<,加仓,3%,,,折价 >15%,2026-01-28
```

| 字段 | 说明 |
|------|------|
| symbol | 标的代码 |
| trigger_price | 触发价格 |
| direction | `<` 低于 / `>` 高于 / `@` 等于 |
| plan | 操作（加仓/减仓/建仓/清仓/不加仓）|
| position | 目标仓位 |
| triggered_date | 触发日期 |
| executed | Y/N（是否执行）|
| reason | 触发条件说明（如折价百分比）|
| created_date | 计划创建日期 |

### 处理规则

1. **新计划**：追加到 CSV
2. **触发执行**：更新 `triggered_date` 和 `executed=Y`
3. **计划变更**：更新原有记录（同 symbol + direction + trigger_price）
4. **同步 research.md**：更新后提醒「交易计划已更新，research.md 引用 trading-plans.csv」

### research.md 引用格式

用 Dataview 动态查询显示：

~~~markdown
## 交易计划

```dataviewjs
const plans = await dv.io.csv("6-data/trading-plans.csv")
const pending = plans.filter(p => p.symbol === "HYPE" && !p.executed)
if (pending.length > 0) {
  const dirMap = {"<": "低于", ">": "高于", "@": "等于"}
  dv.table(["条件", "计划", "仓位"],
    pending.map(p => [`${dirMap[p.direction] || p.direction} $${p.trigger_price}`, p.plan, p.position]))
} else { dv.paragraph("无待执行计划") }
```

**逻辑**：[简要说明买入逻辑]
~~~

---

## 机会识别提取

处理日志时，如果发现 `## 机会` section，提取到 `6-data/opportunities.csv`。

### 触发条件

日志中包含 `## 机会` section。

### 日志格式

```markdown
## 机会

- KNTQ：时光机，生态头部+低估，买 1%（先上车）
- SOL：回调，跌破支撑，❌ 不买（等更低）
```

格式：`标的：类型，信号，决策（理由）`

### CSV 格式

`6-data/opportunities.csv`：

```csv
date,symbol,type,signal,decision,position,reason,result
2026-01-28,KNTQ,时光机,生态头部+5000万FDV,买,1%,先上车,
```

| 字段 | 说明 |
|------|------|
| date | 日期 |
| symbol | 标的 |
| type | 机会类型（时光机/低估/催化剂等） |
| signal | 识别信号 |
| decision | 买/不买 |
| position | 仓位（如 1%） |
| reason | 理由 |
| result | 结果（后续复盘时填写） |

### 复盘用途

定期统计：
- 看到了多少机会？
- 行动了多少？
- 不行动的理由是什么？
- 结果如何？（Type 2 错误识别）

---

## 收尾

10. **检查是否更新 MEMORY**
    - 发现新的投资教训？
    - 识别出重复犯的错误？
    - 有则更新 `.claude/MEMORY.md`，无则跳过
