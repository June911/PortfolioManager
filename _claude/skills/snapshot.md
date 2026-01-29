# Skill: Snapshot

保存当前组合快照，用于历史追踪。

## 触发词

- "保存快照"
- "snapshot"

## 输入

- `6-data/holdings.csv` — 当前持仓
- `6-data/nav.csv` — 历史净值

## 输出

保存到 `9-outputs/snapshots/YYYY-MM-DD.md`

## 输出格式

```markdown
# 组合快照 (YYYY-MM-DD)

## 总览

| 指标 | 数值 |
|------|------|
| 总市值 | $XXX,XXX |
| 较上次快照 | +X.X% |
| 持仓数量 | XX |

## Bucket 分布

| Bucket | 市值 | 占比 | 目标 | 偏离 |
|--------|------|------|------|------|
| FirstCore | $XXX | XX% | 50% | +X% |
| SecondCore | $XXX | XX% | 15% | -X% |
| Satellite | $XXX | XX% | 5% | +X% |
| StableFarm | $XXX | XX% | 30% | -X% |

## 资产类型

| 类型 | 市值 | 占比 |
|------|------|------|
| Stock | $XXX | XX% |
| Crypto | $XXX | XX% |
| Stable | $XXX | XX% |

## 持仓明细

### FirstCore

| Symbol | Name | 数量 | 价格 | 市值 | 占比 |
|--------|------|------|------|------|------|
| BTC | Bitcoin | X.XX | $XX,XXX | $XXX,XXX | XX% |
| ... |

### SecondCore
...

### Satellite
...

### StableFarm
...

## 备注

（可选：本周重要变动、调仓记录等）
```

## 执行步骤

1. **读取持仓数据**
   - 读取 `6-data/holdings.csv`
   - 计算每个持仓的市值

2. **计算统计**
   - 总市值
   - Bucket 分布和偏离度
   - 资产类型分布

3. **对比历史**
   - 读取上一次快照或 nav.csv
   - 计算变化百分比

4. **生成快照文件**
   - 按格式输出
   - 保存到 `9-outputs/snapshots/YYYY-MM-DD.md`

5. **更新净值记录**
   - 运行 `python3 7-scripts/update.py --nav`

## 注意事项

- 快照是时点数据，不要修改历史快照
- 建议每周保存一次（每周检查流程的最后一步）
- 如有重要调仓，在备注中记录
