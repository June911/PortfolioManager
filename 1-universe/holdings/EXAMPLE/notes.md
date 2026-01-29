# EXAMPLE Holdings Notes

## Overview

Brief description of the holding and investment thesis.

## Why I Own It

- Reason 1
- Reason 2
- Reason 3

## Risks

- Risk 1
- Risk 2

## Trading History

```dataview
TABLE date, action, quantity, price, note
FROM "6-data/trades.csv"
WHERE symbol = "EXAMPLE"
SORT date DESC
```

## Trading Plans

```dataview
TABLE trigger_price, direction, plan, position
FROM "6-data/trading-plans.csv"
WHERE symbol = "EXAMPLE" AND !executed
```
