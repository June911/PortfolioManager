# 投资组合管理系统

基于 Claude Code 的个人投资组合管理系统。

## 功能特点

- **持仓跟踪** - 管理股票、加密货币、稳定资产
- **分桶配置** - 按信念度分层（FirstCore / SecondCore / Satellite / StableFarm）
- **交易计划** - 设置价格触发条件，跟踪执行情况
- **事件日历** - 跟踪财报、宏观事件、催化剂
- **自动看板** - 生成带图表的 HTML 仪表盘
- **投资分析** - 多 Agent 深度研究系统（股票 & 加密货币）
- **记忆系统** - 积累投资教训

## 环境要求

- [Claude Code](https://github.com/anthropics/claude-code) CLI
- [Obsidian](https://obsidian.md/)（可选，用 Dataview 查看笔记）
- Python 3.8+（用于价格更新）

## 快速开始

1. Clone 这个 repo
2. 用 Claude Code 打开：`claude .`
3. 试试这些命令：
   - "更新价格" - 获取最新价格
   - "看板" - 生成 HTML 仪表盘
   - "事件提醒" - 查看近期事件
   - "分析组合" - 获取调仓建议

## 目录结构

```
.
├── _claude/              # Claude Code 配置
│   ├── CLAUDE.md         # 主指令文件
│   ├── MEMORY.md         # 投资教训
│   ├── skills/           # Skill 定义
│   └── agents/           # Agent 配置
├── 0-journal/            # 每日投资日志
├── 1-universe/           # 持仓与观察
│   ├── holdings/         # 当前持仓
│   └── watchlist/        # 观察列表
├── 2-rules/              # 投资规则与原则
├── 3-meta/               # 方法论与思维模型
│   ├── masters/          # 投资大师笔记
│   ├── mental-models/    # 思维框架
│   └── methodologies/    # 估值方法
├── 4-snapshots/          # 组合快照
├── 5-reviews/            # 定期复盘
├── 6-data/               # CSV 数据文件
│   ├── holdings.csv      # 持仓数据
│   ├── prices.csv        # 价格历史
│   ├── trades.csv        # 交易记录
│   ├── trading-plans.csv # 交易计划
│   ├── nav.csv           # 净值历史
│   ├── events.csv        # 事件日历
│   └── cashflow.csv      # 出入金记录
├── 7-scripts/            # 自动化脚本
│   └── update.py         # 价格更新 & 看板生成
└── 9-outputs/            # 生成的报告
```

## 常用命令

| 命令 | 说明 |
|------|------|
| "更新价格" | 获取最新加密货币和股票价格 |
| "看板" | 生成 HTML 组合仪表盘 |
| "处理日志" | 从日志提取交易记录 |
| "分析 [标的]" | 深度分析某个标的 |
| "事件提醒" | 查看近期事件 |
| "每周检查" | 完整组合检查 |

## 数据格式

### holdings.csv
```csv
symbol,name,type,bucket,quantity,cost_basis,tags,note
BTC,Bitcoin,crypto,FirstCore,1.5,,"layer1,store-of-value",
```

### trades.csv
```csv
date,symbol,action,quantity,price,note
2025-01-15,BTC,buy,0.5,42000,initial position
```

### trading-plans.csv
```csv
symbol,trigger_price,direction,plan,position,triggered_date,executed,reason,created_date,expired_date
BTC,35000,<,add position,5%,,,good entry,2025-01-01,
```

## 自定义

1. 编辑 `2-rules/` 定义你的投资原则
2. 修改 `_claude/CLAUDE.md` 调整 Claude 行为
3. 在 `6-data/holdings.csv` 添加你的持仓
4. 在 `7-scripts/update.py` 自定义分桶目标

## 隐私说明

`.gitignore` 已默认排除个人数据目录。如需作为模板分享，示例数据位于：
- `6-data/*.csv` - 示例持仓/交易数据
- `0-journal/` - 示例日志
- `1-universe/*/EXAMPLE/` - 示例研究笔记

## 许可证

MIT
