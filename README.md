# Portfolio Manager Template

A personal investment portfolio management system powered by Claude Code.

## Features

- **Portfolio Tracking**: Track holdings across stocks, crypto, and stable assets
- **Bucket-based Allocation**: Organize positions by conviction level (FirstCore, SecondCore, Satellite, StableFarm)
- **Trading Plans**: Set price triggers and track execution
- **Event Calendar**: Track earnings, macro events, and catalysts
- **Automated Dashboard**: Generate HTML dashboard with charts
- **Investment Analysis**: Deep research with multi-agent system (stock & crypto)
- **Memory System**: Accumulate investment lessons over time

## Requirements

- [Claude Code](https://github.com/anthropics/claude-code) CLI
- [Obsidian](https://obsidian.md/) (optional, for note viewing with Dataview)
- Python 3.8+ (for price updates)

## Quick Start

1. Clone this repo
2. Open with Claude Code: `claude .`
3. Try these commands:
   - "Update prices" - fetch latest prices
   - "Generate dashboard" - create HTML dashboard
   - "Check events" - see upcoming events
   - "Analyze portfolio" - get rebalancing suggestions

## Directory Structure

```
.
├── _claude/              # Claude Code configuration
│   ├── CLAUDE.md         # Main instructions
│   ├── MEMORY.md         # Investment lessons
│   ├── skills/           # Skill definitions
│   └── agents/           # Agent configurations
├── 0-journal/            # Daily investment journal
├── 1-universe/           # Holdings and watchlist
│   ├── holdings/         # Current positions
│   └── watchlist/        # Research candidates
├── 2-rules/              # Investment rules and principles
├── 3-meta/               # Methodologies and mental models
│   ├── masters/          # Investment guru notes
│   ├── mental-models/    # Thinking frameworks
│   └── methodologies/    # Valuation methods
├── 4-snapshots/          # Portfolio snapshots
├── 5-reviews/            # Periodic reviews
├── 6-data/               # CSV data files
│   ├── holdings.csv      # Position data
│   ├── prices.csv        # Price history
│   ├── trades.csv        # Trade log
│   ├── trading-plans.csv # Price triggers
│   ├── nav.csv           # Net asset value history
│   ├── events.csv        # Event calendar
│   └── cashflow.csv      # Deposits/withdrawals
├── 7-scripts/            # Automation scripts
│   └── update.py         # Price update & dashboard
└── 9-outputs/            # Generated reports
```

## Key Commands

| Command | Description |
|---------|-------------|
| "Update prices" | Fetch latest crypto & stock prices |
| "Generate dashboard" | Create HTML portfolio dashboard |
| "Process journal" | Extract trades from daily notes |
| "Analyze [SYMBOL]" | Deep dive analysis |
| "Check events" | List upcoming events |
| "Weekly review" | Full portfolio checkup |

## Data Format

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

## Customization

1. Edit `2-rules/` to define your investment principles
2. Modify `_claude/CLAUDE.md` to adjust Claude's behavior
3. Add your holdings to `6-data/holdings.csv`
4. Customize bucket targets in `7-scripts/update.py`

## Privacy

For personal use, uncomment the data exclusions in `.gitignore` to keep your positions private:

```gitignore
# Personal data - UNCOMMENT FOR PRIVATE REPO
0-journal/
1-universe/holdings/*/
6-data/*.csv
...
```

## License

MIT
