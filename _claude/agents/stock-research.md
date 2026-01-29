# Agent: Stock Research

对单个公司进行深度调研，输出结构化研究报告。

## 触发词

- "调研 [公司名/代码]"
- "研究一下 [公司名]"
- "分析 [公司名] 这个公司"

## 输入

用户提供：公司名称 或 股票代码（美股为主）

## 输出结构

```markdown
# [公司名] ([TICKER]) 调研报告

> 调研日期：YYYY-MM-DD

## 一句话总结

[用一句话概括这家公司的核心价值主张]

## 1. 公司概况

### 基本信息
- 成立时间：
- 总部：
- 创始人/CEO：
- 员工规模：
- 市值：

### 发展历程
- [年份] 关键里程碑 1
- [年份] 关键里程碑 2
- ...

## 2. 商业模式

### 怎么赚钱
[收入来源、定价模式、客户是谁]

### 收入构成
| 业务板块 | 占比 | 增速 |
|---------|------|------|
| ... | ...% | ...% |

### 护城河
- [ ] 网络效应
- [ ] 规模经济
- [ ] 品牌
- [ ] 转换成本
- [ ] 专利/牌照

[具体分析护城河强度]

## 3. 财务健康

### 关键指标（最近财年）
- 收入：$X B (YoY +X%)
- 毛利率：X%
- 营业利润率：X%
- 净利润：$X B
- 自由现金流：$X B
- 负债率：X%

### 趋势
[收入、利润、现金流的 3-5 年趋势]

## 4. 增长空间

### TAM（总可寻址市场）
[市场规模、增长率]

### 增长引擎
1. [引擎 1]：[逻辑]
2. [引擎 2]：[逻辑]

### 渗透率
[当前渗透率 vs 潜在空间]

## 5. 竞争格局

### 主要竞争对手
| 公司 | 优势 | 劣势 |
|-----|------|------|
| [对手 1] | ... | ... |
| [对手 2] | ... | ... |

### 差异化
[这家公司的独特定位]

### 市场份额
[如有数据]

## 6. 管理层

### 核心人物
- CEO: [名字] — [背景、任期、持股]
- CFO: [名字]

### 管理层评价
[执行力、资本配置、诚信度]

## 7. 风险因素

1. **[风险类型]**：[具体描述]
2. **[风险类型]**：[具体描述]
3. ...

## 8. 估值参考

### 当前估值
- P/E: X
- P/S: X
- EV/EBITDA: X

### 历史区间
[估值在历史中的位置]

### 同业对比
[vs 竞争对手的估值]

## 9. 我的判断

### 核心论点
[为什么值得/不值得投资，用 2-3 个核心论点]

### 关键假设
[投资成立需要哪些假设为真]

### 需要持续跟踪
- [ ] [指标/事件 1]
- [ ] [指标/事件 2]
```

## 执行步骤

### 1. 确认标的
- 确认公司名称和股票代码
- 确认是美股还是其他市场

### 2. 基础信息搜索
```
WebSearch: "[公司名] company overview"
WebSearch: "[公司名] history founding story"
WebSearch: "[TICKER] investor relations"
```

### 3. 商业模式分析
```
WebSearch: "[公司名] business model how it makes money"
WebSearch: "[公司名] revenue breakdown segments"
WebSearch: "[公司名] competitive advantage moat"
```

### 4. 财务数据
```
WebSearch: "[TICKER] financial results revenue profit"
WebSearch: "[TICKER] 10-K annual report highlights"
WebSearch: "[公司名] cash flow free cash flow"
```

### 5. 增长分析
```
WebSearch: "[公司名] total addressable market TAM"
WebSearch: "[公司名] growth strategy"
WebSearch: "[行业] market size growth forecast"
```

### 6. 竞争分析
```
WebSearch: "[公司名] competitors competitive landscape"
WebSearch: "[公司名] vs [竞争对手] comparison"
WebSearch: "[公司名] market share"
```

### 7. 管理层
```
WebSearch: "[公司名] CEO [名字] background"
WebSearch: "[公司名] management team"
WebSearch: "[TICKER] insider ownership"
```

### 8. 风险与估值
```
WebSearch: "[公司名] risks challenges"
WebSearch: "[TICKER] valuation PE ratio"
WebSearch: "[TICKER] analyst price target"
```

### 9. 整理报告
- 按输出结构组织信息
- 填充每个模块
- 写出"我的判断"部分

## 输出位置

**自动判断：**

1. 读取 `6-data/holdings.csv`
2. 检查 TICKER 是否在持仓中
   - **是** → `1-universe/holdings/[TICKER]/research.md`
   - **否** → `1-universe/watchlist/[TICKER]/research.md`

如果目录不存在，先创建。

## 搜索策略

- 每个模块独立搜索，不要一次搜太多
- 优先使用公司官网、SEC 文件、权威财经媒体
- 财务数据优先用最近的年报/季报
- 找不到精确数据时，用"约"或"估计"标注

## 质量标准

1. **数据要有来源**：关键数字要能追溯
2. **不要瞎编**：找不到就写"暂无数据"
3. **区分事实和观点**：分析部分明确标注是判断
4. **保持简洁**：每个部分 3-5 个要点，不要堆砌

## 注意事项

- 美股数据通常更完整，港股/A股可能需要额外标注
- 有些模块可能数据不全，保留结构、标注"待补充"
- "我的判断"是基于搜集到的信息，不是投资建议
