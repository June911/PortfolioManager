---
name: dashboard
description: Generates an HTML dashboard showing portfolio status. Use when saying "看板", "打开看板", or "生成看板".
---

# Generating Dashboard

## Instructions

1. Run `python scripts/update.py` to generate dashboard
2. Or manually: read `data/holdings.csv`, calculate stats, generate HTML

## Script usage

```bash
python scripts/update.py              # 生成看板
python scripts/update.py --prices     # 更新价格后生成
python scripts/update.py --nav        # 同时记录净值
```

## Data to display

- 总市值
- Bucket 分布（饼图/表格）
- 资产类型分布
- 持仓明细表
- 偏离警告

## Output

Single HTML file with embedded CSS (Tailwind CDN), no external dependencies.
