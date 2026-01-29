---
name: querying-coingecko
description: Queries cryptocurrency prices and market data from CoinGecko Pro API. Use when asking about crypto prices, market cap, trading volume, or price changes.
allowed-tools: Bash(python:*), Read, Write
---

# Querying CoinGecko Pro API

## Setup

```python
import requests
import os

API_KEY = os.environ.get("CG_PRO_API_KEY")
BASE_URL = "https://pro-api.coingecko.com/api/v3"
HEADERS = {"x-cg-pro-api-key": API_KEY}
```

## Quick Reference

### Get Price (with 24h change, market cap, volume)

```python
def get_price(coin_ids: str, vs_currency: str = "usd") -> dict:
    """Get current price. coin_ids can be comma-separated: 'bitcoin,ethereum'"""
    resp = requests.get(f"{BASE_URL}/simple/price", headers=HEADERS, params={
        "ids": coin_ids,
        "vs_currencies": vs_currency,
        "include_24hr_change": "true",
        "include_market_cap": "true",
        "include_24hr_vol": "true"
    })
    return resp.json()
```

### Get Market Data (top coins ranked by market cap)

```python
def get_markets(vs_currency: str = "usd", per_page: int = 100) -> list:
    """Get market data for coins sorted by market cap."""
    resp = requests.get(f"{BASE_URL}/coins/markets", headers=HEADERS, params={
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": per_page,
        "price_change_percentage": "1h,24h,7d"
    })
    return resp.json()
```

### Get Coin Details

```python
def get_coin(coin_id: str) -> dict:
    """Get full metadata and market data for a coin."""
    resp = requests.get(f"{BASE_URL}/coins/{coin_id}", headers=HEADERS, params={
        "localization": "false",
        "tickers": "false",
        "community_data": "false",
        "developer_data": "false"
    })
    return resp.json()
```

### Get Historical Prices

```python
def get_history(coin_id: str, days: int = 30, vs_currency: str = "usd") -> dict:
    """Get historical price, market cap, volume. Returns arrays of [timestamp, value]."""
    resp = requests.get(f"{BASE_URL}/coins/{coin_id}/market_chart", headers=HEADERS, params={
        "vs_currency": vs_currency,
        "days": days
    })
    return resp.json()  # {"prices": [[ts, price], ...], "market_caps": [...], "total_volumes": [...]}
```

### Get OHLC Data

```python
def get_ohlc(coin_id: str, days: int = 30, vs_currency: str = "usd") -> list:
    """Get OHLC candles. Returns [[timestamp, open, high, low, close], ...]"""
    resp = requests.get(f"{BASE_URL}/coins/{coin_id}/ohlc", headers=HEADERS, params={
        "vs_currency": vs_currency,
        "days": days
    })
    return resp.json()
```

### Search Coins

```python
def search(query: str) -> dict:
    """Search for coins, categories, exchanges."""
    resp = requests.get(f"{BASE_URL}/search", headers=HEADERS, params={"query": query})
    return resp.json()  # {"coins": [...], "exchanges": [...], "categories": [...]}
```

### Get Trending

```python
def get_trending() -> dict:
    """Get trending coins, NFTs, categories in last 24h."""
    resp = requests.get(f"{BASE_URL}/search/trending", headers=HEADERS)
    return resp.json()
```

### Top Gainers/Losers (Pro)

```python
def get_gainers_losers(vs_currency: str = "usd", duration: str = "24h") -> dict:
    """Get top 30 gainers and losers. duration: 1h, 24h, 7d, 14d, 30d, 60d, 1y"""
    resp = requests.get(f"{BASE_URL}/coins/top_gainers_losers", headers=HEADERS, params={
        "vs_currency": vs_currency,
        "duration": duration
    })
    return resp.json()
```

## Common Coin IDs

| Coin | ID | Coin | ID |
|------|-----|------|-----|
| Bitcoin | bitcoin | Solana | solana |
| Ethereum | ethereum | BNB | binancecoin |
| XRP | ripple | Dogecoin | dogecoin |
| Cardano | cardano | USDT | tether |
| USDC | usd-coin | Avalanche | avalanche-2 |

## Rate Limits

Pro API: 500 calls/min. Add `time.sleep(0.2)` between batch requests.

## Full API Reference

For detailed endpoint docs, see `references/llms.md` in this skill directory.

Key endpoint categories:
- **Simple**: `/simple/price`, `/simple/token_price/{platform}`
- **Coins**: `/coins/list`, `/coins/markets`, `/coins/{id}`, `/coins/{id}/market_chart`
- **On-chain**: `/onchain/simple/networks/{network}/token_price/{address}`
- **Trending**: `/search/trending`
- **Global**: `/global`, `/global/decentralized_finance_defi`
