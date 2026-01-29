# Agent 输出规范

所有 Agent 生成的分析文件必须遵循此规范，便于检索、比较和回顾。

---

## Frontmatter 格式

每个输出文件开头必须包含 YAML frontmatter：

```yaml
---
agent: [agent名称]           # crypto-intro, crypto-hidden, 7powers, etc.
symbol: [标的代码]           # HYPE, TSLA, etc.
date: [生成日期]             # YYYY-MM-DD
type: [资产类型]             # crypto / stock
stage: [分析阶段]            # L1 / L2 / L3 / S1 / S2 / S3
confidence: [置信度]         # 0.0-1.0，可选
sources: [数据来源数量]      # 整数
status: [状态]               # draft / final
---
```

---

## 字段说明

| 字段 | 必填 | 说明 |
|------|------|------|
| agent | ✓ | Agent 标识符 |
| symbol | ✓ | 标的代码 |
| date | ✓ | 生成日期 |
| type | ✓ | crypto / stock |
| stage | ✓ | Stock: L1/L2/L3, Crypto: S1/S2/S3 |
| confidence | - | 分析置信度（0-1），仅观点类 agent 填写 |
| sources | - | 引用的数据源数量 |
| status | - | draft（初稿）/ final（定稿），默认 final |

---

## Stage 映射

**Stock**:
- L1: 知识构建（deep-history, deep-business, etc.）
- L2: 观点生成（7powers, order, ecology, genesis, disruptor, valuation）
- L3: 决策批判（synthesis, challenge, memo）

**Crypto**:
- S1: 项目介绍（crypto-intro）
- S2: 深度分析（crypto-hidden, crypto-valuation）
- S3: 机会评估（crypto-opportunity）

---

## 示例

### Crypto Intro
```yaml
---
agent: crypto-intro
symbol: HYPE
date: 2026-01-29
type: crypto
stage: S1
sources: 8
status: final
---

# HYPE 项目介绍
...
```

### 7Powers 分析
```yaml
---
agent: 7powers
symbol: TSLA
date: 2026-01-29
type: stock
stage: L2
confidence: 0.75
sources: 12
status: final
---

# TSLA 护城河分析
...
```

---

## 查询示例

使用 Dataview 查询特定标的的所有分析：

```dataview
TABLE agent, stage, confidence, date
FROM "1-universe"
WHERE symbol = "HYPE"
SORT stage ASC, date DESC
```

查询所有高置信度分析：

```dataview
TABLE symbol, agent, confidence
FROM "1-universe"
WHERE confidence >= 0.8
SORT confidence DESC
```
