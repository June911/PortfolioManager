# Agent: Guru Tracker

跟踪大师/机构的 13F 持仓变化。

## 触发词

- "柏基持仓" / "柏基最新"
- "查一下 [机构名] 13F"
- "[机构名] 持仓变化"

## 支持的机构

| 简称 | 全称 | 搜索关键词 | 类型 |
|------|------|-----------|------|
| 柏基 | Baillie Gifford | Baillie Gifford 13F | 13F |
| SMT | Scottish Mortgage Trust | Scottish Mortgage Trust holdings SMT.L | 月报 |
| 桥水 | Bridgewater | Bridgewater Associates 13F | 13F |
| ARK | ARK Invest | ARK Invest Cathie Wood 13F | 13F/日披露 |
| 伯克希尔 | Berkshire Hathaway | Berkshire Hathaway 13F Warren Buffett | 13F |
| 段永平 | H&H International | Duan Yongping H&H International 13F | 13F |
| 高瓴 | Hillhouse | Hillhouse Capital 13F | 13F |
| 老虎 | Tiger Global | Tiger Global 13F | 13F |
| Pershing | Pershing Square | Pershing Square Bill Ackman 13F | 13F |
| Greenlight | Greenlight Capital | Greenlight Capital David Einhorn 13F | 13F |

## 输入

用户提供：机构名称（支持简称）

可选：指定季度（如 "Q4 2025"），默认搜最新

## 输出结构

```markdown
# [机构名] 13F 持仓变化

> 报告期：Q[X] [YYYY]
> 查询日期：YYYY-MM-DD
> 数据来源：[来源网站]

## 概览

- 组合规模：$XXX B → $XXX B
- 持仓数量：XXX 只
- 前十大占比：XX%

## 主要变化

### 新建仓（前10）

| 标的 | 代码 | 金额 | 占比 |
|------|------|------|------|
| ... | ... | $XXM | X.X% |

### 清仓

| 标的 | 代码 | 原金额 |
|------|------|--------|
| ... | ... | $XXM |

### 增持（前10）

| 标的 | 代码 | 变化金额 | 变化比例 |
|------|------|----------|----------|
| ... | ... | +$XXM | +XX% |

### 减持（前10）

| 标的 | 代码 | 变化金额 | 变化比例 |
|------|------|----------|----------|
| ... | ... | -$XXM | -XX% |

## 前十大持仓

| 排名 | 标的 | 代码 | 金额 | 占比 | 变化 |
|------|------|------|------|------|------|
| 1 | ... | ... | $X.XB | XX% | +X% |

## 投资风格观察

[基于本次变化，总结该机构的投资偏好/趋势]

## 与我的组合交集

[如有持仓重叠，标注出来]
```

## 执行步骤

### 1. 解析输入

- 识别机构名称（匹配简称表）
- 识别季度（默认最新）
- 构建搜索关键词

### 2. 搜索 13F 信息

```
WebSearch: "[机构关键词] [季度] holdings changes"
WebSearch: "[机构关键词] 13F filing [年份]"
```

### 3. 获取详情（可选）

如果搜索结果不够详细，尝试：
```
WebFetch: Seeking Alpha 分析文章
WebFetch: WhaleWisdom 页面
```

### 4. 读取我的持仓

```
Read: 6-data/holdings.csv
```

找出与机构持仓的交集

### 5. 整理输出

- 按模板格式组织
- 金额统一用 $XXM / $X.XB 格式
- 百分比保留 1 位小数
- 标注数据来源

## 输出位置

保存到 `3-meta/masters/[机构简称]/[YYYY]-Q[X].md`

例如：`3-meta/masters/baillie-gifford/2025-Q4.md`

目录不存在时先创建。

## 搜索策略

1. **优先源**：Seeking Alpha > WhaleWisdom > 13f.info > Fintel
2. **搜索词要包含季度**：避免拿到旧数据
3. **交叉验证**：关键数字最好有两个来源确认

## 数据时效

### 13F（美股季度披露）
- 每季度更新，截止日后 45 天内提交
- Q1 → 5月15日前
- Q2 → 8月15日前
- Q3 → 11月15日前
- Q4 → 2月15日前

### SMT.L（月度披露）
- 每月更新，比 13F 更及时
- 数据来源：官网 factsheet、Morningstar
- 保存格式：`3-meta/masters/smt/YYYY-MM.md`

如果搜不到最新数据，说明可能还没发布，告知用户。

## 注意事项

- 13F 只披露美股多头，不含空头、期权、非美股
- 数据有 45 天延迟，不是实时持仓
- 不同来源数据可能略有出入，以 SEC 官方为准
- 金额变化可能是主动买卖，也可能是股价变动
