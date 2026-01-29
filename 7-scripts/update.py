#!/usr/bin/env python3
"""
投资组合更新脚本

功能：
1. 读取 holdings.csv
2. 获取 crypto 价格（CoinGecko）
3. 计算组合统计
4. 生成 HTML 看板
5. 更新 nav.csv

用法：
    python 7-scripts/update.py              # 生成看板
    python 7-scripts/update.py --prices     # 更新价格后生成看板
    python 7-scripts/update.py --nav        # 记录今日净值
"""

import csv
import json
import urllib.request
from datetime import datetime
from pathlib import Path
import argparse

# 路径配置
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "6-data"
OUTPUT_DIR = BASE_DIR / "9-outputs"

# 价格变动提醒阈值
ALERT_THRESHOLD = 0.08  # 8% 涨跌触发提醒

# 目标配置（区间）
TARGETS = {
    "FirstCore": (0.40, 0.60),
    "SecondCore": (0.10, 0.20),
    "Satellite": (0.00, 0.10),
    "StableFarm": (0.30, 0.40),
}

# CoinGecko ID 映射（只有 crypto）
# Add your crypto holdings here
COINGECKO_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    # "AAVE": "aave",
    # "HYPE": "hyperliquid",
}

# Yahoo Finance symbol 映射
# Add your stock holdings here
# For non-US stocks, use the Yahoo Finance symbol format:
#   - Hong Kong: 0700.HK (Tencent)
#   - China A-shares: 600519.SS (Moutai)
#   - London: SMT.L (Scottish Mortgage)
YAHOO_SYMBOLS = {
    "AAPL": "AAPL",
    "GOOGL": "GOOGL",
    "NVDA": "NVDA",
    # "TSLA": "TSLA",
    # "BRK.B": "BRK-B",
}


def load_cashflow():
    """读取出入金记录，计算本金"""
    cashflow_file = DATA_DIR / "cashflow.csv"
    if not cashflow_file.exists():
        return [], 0

    records = []
    total_principal = 0
    with open(cashflow_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["amount"] = float(row["amount"])
            records.append(row)
            if row["type"] == "deposit":
                total_principal += row["amount"]
            elif row["type"] == "withdraw":
                total_principal -= row["amount"]

    return records, total_principal


def load_holdings():
    """读取持仓数据（不含价格）"""
    holdings = []
    with open(DATA_DIR / "holdings.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["quantity"] = float(row["quantity"])
            holdings.append(row)
    return holdings


def save_holdings(holdings):
    """保存持仓数据（不含价格）"""
    fieldnames = ["symbol", "name", "type", "bucket", "quantity", "cost_basis", "tags", "note"]
    with open(DATA_DIR / "holdings.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for h in holdings:
            row = {k: h.get(k, "") for k in fieldnames}
            writer.writerow(row)


def load_price_history():
    """读取价格历史数据，返回 {symbol: [{date, price}, ...]}"""
    history = {}
    prices_file = DATA_DIR / "prices.csv"
    if prices_file.exists():
        with open(prices_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                symbol = row["symbol"]
                if symbol not in history:
                    history[symbol] = []
                history[symbol].append({
                    "date": row["date"],
                    "price": float(row["price"])
                })
    return history


def get_latest_prices(history):
    """从历史数据中提取每个 symbol 的最新价格"""
    prices = {}
    for symbol, records in history.items():
        if records:
            # 按日期排序取最新
            latest = max(records, key=lambda x: x["date"])
            prices[symbol] = {
                "price": latest["price"],
                "updated": latest["date"]
            }
    return prices


def get_yesterday_prices(history, today):
    """获取昨日（或最近一个非今天的）价格"""
    yesterday = {}
    for symbol, records in history.items():
        # 找到最近一个不是今天的记录
        past_records = [r for r in records if r["date"] < today]
        if past_records:
            latest = max(past_records, key=lambda x: x["date"])
            yesterday[symbol] = latest["price"]
    return yesterday


def save_price_history(history):
    """保存价格历史数据"""
    fieldnames = ["symbol", "date", "price"]
    with open(DATA_DIR / "prices.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for symbol in sorted(history.keys()):
            for record in sorted(history[symbol], key=lambda x: x["date"]):
                writer.writerow({
                    "symbol": symbol,
                    "date": record["date"],
                    "price": record["price"]
                })


def load_prices():
    """读取价格数据（兼容接口）"""
    history = load_price_history()
    return get_latest_prices(history)


def save_prices(prices):
    """保存价格数据（兼容接口，追加到历史）"""
    history = load_price_history()
    for symbol, data in prices.items():
        if symbol not in history:
            history[symbol] = []
        # 检查今天是否已有记录
        today_record = next((r for r in history[symbol] if r["date"] == data["updated"]), None)
        if today_record:
            today_record["price"] = data["price"]
        else:
            history[symbol].append({
                "date": data["updated"],
                "price": data["price"]
            })
    save_price_history(history)


def merge_holdings_prices(holdings, prices):
    """合并持仓和价格数据"""
    for h in holdings:
        symbol = h["symbol"]
        if symbol in prices:
            h["price"] = prices[symbol]["price"]
            h["updated"] = prices[symbol]["updated"]
        else:
            h["price"] = 0
            h["updated"] = ""
        h["value"] = h["quantity"] * h["price"]
    return holdings


def fetch_crypto_prices():
    """从 CoinGecko 获取 crypto 价格"""
    ids = ",".join(COINGECKO_IDS.values())
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd"

    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode())

        prices = {}
        for symbol, cg_id in COINGECKO_IDS.items():
            if cg_id in data:
                prices[symbol] = data[cg_id]["usd"]
        return prices
    except Exception as e:
        print(f"获取 crypto 价格失败: {e}")
        return {}


def fetch_stock_prices():
    """从 Yahoo Finance 获取股票价格"""
    prices = {}

    for symbol, yahoo_symbol in YAHOO_SYMBOLS.items():
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}?interval=1d&range=1d"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode())

            result = data.get("chart", {}).get("result", [])
            if result:
                meta = result[0].get("meta", {})
                price = meta.get("regularMarketPrice")
                currency = meta.get("currency", "USD")

                if price:
                    # 汇率（2026-01 更新）
                    # 港股转换为 USD
                    if currency == "HKD":
                        price = price / 7.8
                    # A股转换为 USD
                    elif currency == "CNY":
                        price = price / 7.0
                    # 伦敦股票：便士转英镑再转 USD
                    elif currency == "GBp":  # pence
                        price = price / 100 * 1.38

                    prices[symbol] = round(price, 2)
        except Exception as e:
            print(f"  获取 {symbol} 失败: {e}")

    return prices


def update_prices_data(current_prices):
    """更新价格数据（只更新 prices.csv），并检测大幅波动"""
    today = datetime.now().strftime("%Y-%m-%d")

    # 获取昨日价格（用于日涨跌计算）
    history = load_price_history()
    yesterday_prices = get_yesterday_prices(history, today)

    # 获取 crypto 价格
    print("获取 crypto 价格...")
    crypto_prices = fetch_crypto_prices()

    # 获取股票价格
    print("获取股票价格...")
    stock_prices = fetch_stock_prices()

    # 合并新价格
    new_prices = {**crypto_prices, **stock_prices}

    updated = []
    alerts = []  # 大幅波动提醒

    for symbol, new_price in new_prices.items():
        old_price = current_prices.get(symbol, {}).get("price", 0)
        change_pct = (new_price - old_price) / old_price * 100 if old_price > 0 else 0
        current_prices[symbol] = {"price": new_price, "updated": today}
        sign = "+" if change_pct >= 0 else ""
        updated.append(f"{symbol}: ${old_price:.2f} → ${new_price:.2f} ({sign}{change_pct:.1f}%)")

        # 计算日涨跌（相对于昨日）
        if symbol in yesterday_prices:
            yesterday_price = yesterday_prices[symbol]
            daily_change = (new_price - yesterday_price) / yesterday_price
            if abs(daily_change) >= ALERT_THRESHOLD:
                direction = "涨" if daily_change > 0 else "跌"
                suggestion = "考虑减仓?" if daily_change > 0 else "考虑加仓?"
                alerts.append({
                    "symbol": symbol,
                    "yesterday": yesterday_price,
                    "today": new_price,
                    "change": daily_change,
                    "direction": direction,
                    "suggestion": suggestion
                })

    if updated:
        print("\n价格已更新:")
        for u in updated:
            print(f"  {u}")

    # 输出大幅波动提醒
    if alerts:
        print("\n" + "="*50)
        print(f"⚠️  大幅波动提醒 (阈值 ±{ALERT_THRESHOLD*100:.0f}%)")
        print("="*50)
        for a in alerts:
            sign = "+" if a["change"] > 0 else ""
            color_start = "\033[92m" if a["change"] > 0 else "\033[91m"  # 绿色涨，红色跌
            color_end = "\033[0m"
            print(f"  {color_start}{a['symbol']}: {sign}{a['change']*100:.1f}% 日{a['direction']}{color_end}")
            print(f"    昨日 ${a['yesterday']:.2f} → 今日 ${a['today']:.2f}  {a['suggestion']}")
        print("="*50 + "\n")

        # 保存到 alerts.csv
        save_alerts(alerts, today)

    return current_prices, alerts


def save_alerts(alerts, date):
    """保存大幅波动提醒到 CSV"""
    alerts_file = DATA_DIR / "alerts.csv"

    # 读取现有记录
    existing = []
    if alerts_file.exists():
        with open(alerts_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            existing = list(reader)

    # 删除今天的旧记录（如果有）
    existing = [r for r in existing if r["date"] != date]

    # 添加新记录
    for a in alerts:
        existing.append({
            "date": date,
            "symbol": a["symbol"],
            "change_pct": f"{a['change']*100:.1f}",
            "yesterday_price": f"{a['yesterday']:.2f}",
            "today_price": f"{a['today']:.2f}",
            "direction": a["direction"],
        })

    # 保存（保留最近 30 天）
    existing = sorted(existing, key=lambda x: x["date"], reverse=True)[:100]

    fieldnames = ["date", "symbol", "change_pct", "yesterday_price", "today_price", "direction"]
    with open(alerts_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(existing)


def load_today_alerts():
    """读取今日的大幅波动提醒"""
    alerts_file = DATA_DIR / "alerts.csv"
    today = datetime.now().strftime("%Y-%m-%d")

    if not alerts_file.exists():
        return []

    alerts = []
    with open(alerts_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["date"] == today:
                alerts.append(row)
    return alerts


def generate_alerts_html(alerts):
    """生成大幅波动提醒 HTML"""
    if not alerts:
        return ""

    html = """<div class="card alerts">
        <div class="card-title">⚠️ 大幅波动</div>
        <table>
            <tr><th>标的</th><th class="r">涨跌</th><th class="r">昨日</th><th class="r">今日</th><th>建议</th></tr>"""

    for a in alerts:
        change = float(a["change_pct"])
        color = "green" if change > 0 else "pink"
        sign = "+" if change > 0 else ""
        suggestion = "考虑减仓?" if change > 0 else "考虑加仓?"
        html += f"""<tr>
            <td>{a['symbol']}</td>
            <td class="r {color}">{sign}{change:.1f}%</td>
            <td class="r dim">${float(a['yesterday_price']):,.2f}</td>
            <td class="r">${float(a['today_price']):,.2f}</td>
            <td class="{color}">{suggestion}</td>
        </tr>"""

    html += "</table></div>"
    return html


def calculate_stats(holdings):
    """计算组合统计"""
    total = sum(h["value"] for h in holdings)

    # 按 bucket 分组
    buckets = {}
    for h in holdings:
        bucket = h["bucket"]
        if bucket not in buckets:
            buckets[bucket] = {"value": 0, "holdings": []}
        buckets[bucket]["value"] += h["value"]
        buckets[bucket]["holdings"].append(h)

    # 计算占比和偏离（相对于区间）
    for bucket, data in buckets.items():
        data["pct"] = data["value"] / total if total > 0 else 0
        target_range = TARGETS.get(bucket, (0, 0))
        data["target_min"] = target_range[0]
        data["target_max"] = target_range[1]
        # 偏离度：区间内为0，超出则计算距离边界的偏离
        pct = data["pct"]
        if pct < target_range[0]:
            data["deviation"] = pct - target_range[0]  # 负数，低于下限
        elif pct > target_range[1]:
            data["deviation"] = pct - target_range[1]  # 正数，高于上限
        else:
            data["deviation"] = 0  # 区间内，正常

    # 按类型分组
    types = {}
    for h in holdings:
        t = h["type"]
        if t not in types:
            types[t] = 0
        types[t] += h["value"]

    # 计算单个持仓占比
    for h in holdings:
        h["pct"] = h["value"] / total if total > 0 else 0

    return {
        "total": total,
        "buckets": buckets,
        "types": types,
        "holdings": holdings,
    }


def load_nav_history():
    """读取历史净值数据"""
    nav_file = DATA_DIR / "nav.csv"
    if not nav_file.exists():
        return []

    with open(nav_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_trading_plans():
    """读取交易计划"""
    plans_file = DATA_DIR / "trading-plans.csv"
    if not plans_file.exists():
        return []

    plans = []
    with open(plans_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["trigger_price"] = float(row["trigger_price"])
            plans.append(row)
    return plans


def save_trading_plans(plans):
    """保存交易计划"""
    fieldnames = ["symbol", "trigger_price", "direction", "plan", "position",
                  "triggered_date", "executed", "reason", "created_date", "expired_date"]
    with open(DATA_DIR / "trading-plans.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in plans:
            row = {k: p.get(k, "") for k in fieldnames}
            # 保持 trigger_price 为数字格式
            row["trigger_price"] = p["trigger_price"]
            writer.writerow(row)


def check_and_alert_triggers(holdings, prices):
    """检查交易计划触发条件，自动标记并提醒"""
    plans = load_trading_plans()
    today = datetime.now().strftime("%Y-%m-%d")

    # 构建价格字典
    price_map = {symbol: data["price"] for symbol, data in prices.items()}

    alerts = []
    updated = False

    for p in plans:
        # 跳过已执行或已过期的
        if p.get("executed") or p.get("expired_date"):
            continue
        # 跳过已触发的（等待记录）
        if p.get("triggered_date"):
            continue

        symbol = p["symbol"]
        current_price = price_map.get(symbol, 0)
        trigger_price = p["trigger_price"]
        direction = p["direction"]

        triggered = False
        if direction == "<" and current_price < trigger_price:
            triggered = True
        elif direction == ">" and current_price > trigger_price:
            triggered = True

        if triggered:
            p["triggered_date"] = today
            updated = True
            alerts.append(f"🔔 {symbol} 触发! 当前 ${current_price:.2f} {direction} ${trigger_price:.0f} → {p['plan']} ({p['position']})")

    if updated:
        save_trading_plans(plans)

    if alerts:
        print("\n" + "="*50)
        print("⚠️  交易计划触发提醒")
        print("="*50)
        for a in alerts:
            print(a)
        print("="*50 + "\n")


def check_triggered_plans(plans, holdings):
    """检查是否有计划被触发，返回分组后的计划"""
    # 构建价格字典
    prices = {h["symbol"]: h["price"] for h in holdings}

    waiting = []      # 等待触发
    triggered = []    # 已触发未记录
    executed = []     # 已执行

    for p in plans:
        symbol = p["symbol"]
        current_price = prices.get(symbol, 0)
        p["current_price"] = current_price

        # 计算距离触发的百分比
        if current_price > 0 and p["trigger_price"] > 0:
            distance = (current_price - p["trigger_price"]) / p["trigger_price"]
            p["distance"] = distance
        else:
            p["distance"] = None

        if p["executed"]:
            # 已执行
            executed.append(p)
        elif p["triggered_date"]:
            # 已触发但未记录执行情况
            triggered.append(p)
        else:
            # 等待触发
            waiting.append(p)

    return {
        "waiting": waiting,
        "triggered": triggered,
        "executed": executed[-5:],  # 只显示最近5条
    }


def generate_trading_plans_html(plans, holdings):
    """生成交易计划 HTML"""
    grouped = check_triggered_plans(plans, holdings)

    if not plans:
        return ""

    html = """<div class="card trading-plans">
        <div class="card-title">交易计划</div>"""

    # 等待触发
    if grouped["waiting"]:
        html += f"""
        <div class="plan-section">
            <div class="plan-head">等待触发 ({len(grouped['waiting'])})</div>
            <table>
                <tr><th>标的</th><th class="r">条件</th><th>计划</th><th class="r">仓位</th><th class="r">当前价</th></tr>"""
        for p in grouped["waiting"]:
            direction_symbol = {"<": "<", ">": ">", "@": "="}.get(p["direction"], p["direction"])
            trigger_str = f"{direction_symbol} ${p['trigger_price']:,.0f}"

            # 接近触发提示
            price_class = ""
            indicator = ""
            if p["distance"] is not None:
                if p["direction"] == "<" and p["distance"] < 0.10:
                    price_class = "orange"
                    indicator = " &#8595;"  # 向下箭头
                elif p["direction"] == ">" and p["distance"] > -0.10:
                    price_class = "orange"
                    indicator = " &#8593;"  # 向上箭头

            html += f"""<tr>
                <td>{p['symbol']}</td>
                <td class="r">{trigger_str}</td>
                <td>{p['plan']}</td>
                <td class="r">{p['position']}</td>
                <td class="r {price_class}">${p['current_price']:,.2f}{indicator}</td>
            </tr>"""
        html += "</table></div>"

    # 已触发未记录
    if grouped["triggered"]:
        html += f"""
        <div class="plan-section">
            <div class="plan-head pink">已触发未记录 ({len(grouped['triggered'])})</div>
            <table>
                <tr><th>标的</th><th class="r">条件</th><th>计划</th><th>触发日期</th><th>状态</th></tr>"""
        for p in grouped["triggered"]:
            direction_symbol = {"<": "<", ">": ">", "@": "="}.get(p["direction"], p["direction"])
            trigger_str = f"{direction_symbol} ${p['trigger_price']:,.0f}"
            html += f"""<tr class="highlight-row">
                <td>{p['symbol']}</td>
                <td class="r">{trigger_str}</td>
                <td>{p['plan']}</td>
                <td>{p['triggered_date']}</td>
                <td class="pink">待记录</td>
            </tr>"""
        html += "</table></div>"

    # 最近执行
    if grouped["executed"]:
        html += f"""
        <div class="plan-section">
            <div class="plan-head dim">最近执行 ({len(grouped['executed'])})</div>
            <table>
                <tr><th>标的</th><th class="r">条件</th><th>计划</th><th>执行日期</th><th>结果</th></tr>"""
        for p in grouped["executed"]:
            direction_symbol = {"<": "<", ">": ">", "@": "="}.get(p["direction"], p["direction"])
            trigger_str = f"{direction_symbol} ${p['trigger_price']:,.0f}"
            result = "Y" if p["executed"] == "Y" else "N"
            result_class = "green" if result == "Y" else "pink"
            html += f"""<tr>
                <td>{p['symbol']}</td>
                <td class="r">{trigger_str}</td>
                <td>{p['plan']}</td>
                <td>{p['triggered_date']}</td>
                <td class="{result_class}">{result}</td>
            </tr>"""
        html += "</table></div>"

    html += "</div>"
    return html


def generate_dashboard(stats):
    """生成 HTML 看板（星空主题）"""
    today = datetime.now().strftime("%Y-%m-%d")
    total = stats["total"]
    buckets = stats["buckets"]
    types = stats["types"]

    # 读取净值历史和出入金
    nav_history = load_nav_history()
    cashflow_records, principal = load_cashflow()

    # 读取交易计划
    trading_plans = load_trading_plans()
    trading_plans_html = generate_trading_plans_html(trading_plans, stats["holdings"])

    # 读取今日大幅波动提醒
    today_alerts = load_today_alerts()
    alerts_html = generate_alerts_html(today_alerts)

    # 计算盈亏
    profit = total - principal
    profit_pct = (profit / principal * 100) if principal > 0 else 0

    # 生成 bucket 行
    bucket_rows = ""
    bucket_order = ["FirstCore", "SecondCore", "Satellite", "StableFarm"]
    for bucket in bucket_order:
        if bucket in buckets:
            data = buckets[bucket]
            dev = data["deviation"]
            # 区间内=正常，超出按偏离度分级
            if dev == 0:
                status_class = "status-normal"
                status = "正常"
                dev_str = ""
            elif abs(dev) < 0.05:
                status_class = "status-watch"
                status = "关注"
                dev_str = f"+{dev*100:.1f}%" if dev > 0 else f"{dev*100:.1f}%"
            else:
                status_class = "status-warning"
                status = "警告"
                dev_str = f"+{dev*100:.1f}%" if dev > 0 else f"{dev*100:.1f}%"

            target_str = f"{data['target_min']*100:.0f}-{data['target_max']*100:.0f}%"
            status_color = "green" if dev == 0 else ("orange" if abs(dev) < 0.05 else "pink")
            bucket_rows += f"""<tr><td>{bucket}</td><td class="r gold">${data['value']:,.0f}</td><td class="r">{data['pct']*100:.1f}%</td><td class="r dim">{target_str}</td><td class="r {status_color}">{status} {dev_str}</td></tr>"""

    # 生成持仓明细
    holdings_html = ""
    for bucket in bucket_order:
        if bucket not in buckets:
            continue
        data = buckets[bucket]
        sorted_holdings = sorted(data["holdings"], key=lambda x: x["value"], reverse=True)

        holdings_html += f"""<div class="bucket"><div class="bucket-head">{bucket} <span class="gold">${data['value']:,.0f}</span> <span class="dim">({data['pct']*100:.1f}%)</span></div>
        <table><tr><th>Symbol</th><th>名称</th><th>类型</th><th class="r">数量</th><th class="r">价格</th><th class="r">市值</th><th class="r">占比</th></tr>"""

        for h in sorted_holdings:
            badge = f"badge-{h['type']}"
            pct_color = "orange" if h["pct"] > 0.20 else ""
            qty_str = f"{h['quantity']:,.2f}" if h["quantity"] != int(h["quantity"]) else f"{int(h['quantity']):,}"
            holdings_html += f"""<tr><td>{h['symbol']}</td><td class="dim">{h['name']}</td><td><span class="badge {badge}">{h['type']}</span></td><td class="r">{qty_str}</td><td class="r">${h['price']:,.2f}</td><td class="r gold">${h['value']:,.0f}</td><td class="r {pct_color}">{h['pct']*100:.2f}%</td></tr>"""

        holdings_html += """</table></div>"""

    # 类型分布
    type_total = sum(types.values())
    type_rows = ""
    for t in ["stock", "crypto", "stable"]:
        if t in types:
            pct = types[t] / type_total * 100
            type_rows += f"""<tr><td>{t.title()}</td><td class="r gold">${types[t]:,.0f}</td><td class="r">{pct:.1f}%</td></tr>"""

    # 生成净值走势数据
    nav_labels = json.dumps([r["date"] for r in nav_history])
    nav_values = json.dumps([int(r["nav"]) for r in nav_history])

    # 生成资金动向表格
    cashflow_rows = ""
    for r in cashflow_records:
        person = r.get("person", "")
        category = r.get("category", "")
        cashflow_rows += f"""<tr><td>{r['date']}</td><td>{person}</td><td class="dim">{category}</td><td class="r gold">${r['amount']:,.0f}</td></tr>"""

    # 生成净值变动表格（最近10条，倒序）
    nav_rows = ""
    for r in reversed(nav_history[-10:]):
        change = float(r["change"]) if r["change"] else 0
        change_pct = float(r["change_pct"]) if r["change_pct"] else 0
        color = "green" if change >= 0 else "pink"
        change_str = f"${change:+,.0f}" if change else "-"
        pct_str = f"{change_pct:+.2f}%" if change_pct else "-"
        nav_rows += f"""<tr><td>{r['date']}</td><td class="r gold">${int(r['nav']):,}</td><td class="r {color}">{change_str}</td><td class="r {color}">{pct_str}</td></tr>"""

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>投资组合</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    :root {{
      --bg: #0a0e17; --card: rgba(255,255,255,0.03); --border: rgba(255,255,255,0.08);
      --text: #e8eaed; --dim: #5a6270; --muted: #8892a0;
      --cyan: #00d9ff; --gold: #ffd700; --green: #00ff88; --pink: #ff6b9d; --orange: #ff9500;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, sans-serif; background: var(--bg); color: var(--text); padding: 1rem; font-size: 13px; }}
    .container {{ max-width: 1100px; margin: 0 auto; }}

    /* Header */
    .header {{ text-align: center; padding: 1rem; background: var(--card); border: 1px solid var(--border); border-radius: 12px; margin-bottom: 1rem; }}
    .total {{ font-size: 2.2rem; font-weight: 700; background: linear-gradient(135deg, var(--cyan), var(--gold)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
    .stats {{ display: flex; justify-content: center; gap: 1.5rem; margin-top: 0.5rem; color: var(--muted); font-size: 0.85rem; }}
    .stats .val {{ margin-left: 0.3rem; font-weight: 600; }}
    .stats .up {{ color: var(--green); }}
    .stats .down {{ color: var(--pink); }}

    /* Chart in header */
    .chart-wrap {{ height: 120px; margin-top: 1rem; }}

    /* Tabs */
    .tabs {{ display: flex; gap: 0.5rem; margin-bottom: 1rem; }}
    .tab {{ padding: 0.4rem 0.8rem; background: var(--card); border: 1px solid var(--border); border-radius: 6px; cursor: pointer; color: var(--muted); font-size: 0.8rem; }}
    .tab:hover {{ border-color: var(--cyan); }}
    .tab.active {{ background: rgba(0,217,255,0.1); border-color: var(--cyan); color: var(--cyan); }}
    .panel {{ display: none; }}
    .panel.active {{ display: block; }}

    /* Cards */
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 0.8rem; margin-bottom: 0.8rem; }}
    .card-title {{ font-size: 0.7rem; color: var(--cyan); text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.5rem; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 0.8rem; }}

    /* Table */
    table {{ width: 100%; border-collapse: collapse; font-size: 0.8rem; }}
    th {{ text-align: left; padding: 0.3rem 0.2rem; color: var(--cyan); font-size: 0.65rem; text-transform: uppercase; font-weight: 500; }}
    td {{ padding: 0.3rem 0.2rem; border-bottom: 1px solid var(--border); }}
    tr:hover {{ background: rgba(0,217,255,0.03); }}
    .r {{ text-align: right; }}
    .gold {{ color: var(--gold); font-weight: 600; }}
    .dim {{ color: var(--dim); }}
    .green {{ color: var(--green); }}
    .pink {{ color: var(--pink); }}
    .orange {{ color: var(--orange); }}

    /* Badge */
    .badge {{ display: inline-block; padding: 0.1rem 0.3rem; border-radius: 8px; font-size: 0.6rem; text-transform: uppercase; }}
    .badge-stock {{ background: rgba(126,200,227,0.15); color: #7ec8e3; }}
    .badge-crypto {{ background: rgba(255,107,157,0.15); color: var(--pink); }}
    .badge-stable {{ background: rgba(0,255,136,0.15); color: var(--green); }}

    /* Bucket */
    .bucket {{ margin-bottom: 0.8rem; }}
    .bucket-head {{ font-size: 0.8rem; font-weight: 600; margin-bottom: 0.3rem; display: flex; align-items: center; gap: 0.4rem; }}
    .bucket-head::before {{ content: '▸'; color: var(--cyan); }}

    /* Trading Plans */
    .trading-plans {{ margin-bottom: 0.8rem; }}
    .plan-section {{ margin-bottom: 0.6rem; }}
    .plan-head {{ font-size: 0.75rem; font-weight: 600; margin-bottom: 0.3rem; color: var(--muted); }}
    .plan-head.pink {{ color: var(--pink); }}
    .plan-head.dim {{ color: var(--dim); }}
    .highlight-row {{ background: rgba(255,107,157,0.08); }}

    /* Alerts */
    .alerts {{ border: 1px solid var(--orange); background: rgba(255,149,0,0.08); }}
    .alerts .card-title {{ color: var(--orange); }}

    @media (max-width: 768px) {{
      .grid {{ grid-template-columns: 1fr; }}
      .total {{ font-size: 1.8rem; }}
      .stats {{ flex-wrap: wrap; gap: 0.8rem; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="total">${total:,.0f}</div>
      <div class="stats">
        <span>本金 <span class="val dim">${principal:,.0f}</span></span>
        <span>盈亏 <span class="val {'up' if profit >= 0 else 'down'}">${profit:+,.0f}</span></span>
        <span>收益率 <span class="val {'up' if profit >= 0 else 'down'}">{profit_pct:+.2f}%</span></span>
      </div>
      <div class="chart-wrap"><canvas id="navChart"></canvas></div>
    </div>

    <div class="tabs">
      <div class="tab active" onclick="showTab('portfolio')">组合</div>
      <div class="tab" onclick="showTab('records')">记录</div>
    </div>

    <!-- 组合 -->
    <div id="portfolio" class="panel active">
      <div class="grid">
        <div class="card">
          <div class="card-title">Bucket 分布</div>
          <table>
            <tr><th>Bucket</th><th class="r">市值</th><th class="r">实际</th><th class="r">目标</th><th class="r">状态</th></tr>
            {bucket_rows}
          </table>
        </div>
        <div class="card">
          <div class="card-title">资产类型</div>
          <table>
            <tr><th>类型</th><th class="r">市值</th><th class="r">占比</th></tr>
            {type_rows}
          </table>
        </div>
      </div>
      {alerts_html}
      {trading_plans_html}
      <div class="card">
        {holdings_html}
      </div>
    </div>

    <!-- 记录 -->
    <div id="records" class="panel">
      <div class="grid">
        <div class="card">
          <div class="card-title">净值变动</div>
          <table>
            <tr><th>日期</th><th class="r">净值</th><th class="r">变动</th><th class="r">涨跌</th></tr>
            {nav_rows}
          </table>
        </div>
        <div class="card">
          <div class="card-title">出入金</div>
          <table>
            <tr><th>日期</th><th>人员</th><th>类别</th><th class="r">金额</th></tr>
            {cashflow_rows}
          </table>
        </div>
      </div>
    </div>

    <div style="text-align:center; color:var(--dim); font-size:0.7rem; margin-top:0.8rem;">{today}</div>
  </div>

  <script>
    function showTab(id) {{
      document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
      document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
      document.getElementById(id).classList.add('active');
      event.target.classList.add('active');
    }}

    // 初始化图表
    new Chart(document.getElementById('navChart').getContext('2d'), {{
      type: 'line',
      data: {{
        labels: {nav_labels},
        datasets: [{{
          data: {nav_values},
          borderColor: '#00d9ff',
          backgroundColor: 'rgba(0,217,255,0.08)',
          borderWidth: 1.5,
          fill: true,
          tension: 0.3,
          pointRadius: 0,
        }}]
      }},
      options: {{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {{ legend: {{ display: false }}, tooltip: {{ enabled: true }} }},
        scales: {{
          x: {{ display: false }},
          y: {{ display: false }}
        }}
      }}
    }});
  </script>
</body>
</html>"""

    OUTPUT_DIR.mkdir(exist_ok=True)
    with open(OUTPUT_DIR / "dashboard.html", "w", encoding="utf-8") as f:
        f.write(html)

    print(f"看板已生成: {OUTPUT_DIR / 'dashboard.html'}")


def update_nav(total):
    """更新净值记录"""
    today = datetime.now().strftime("%Y-%m-%d")
    nav_file = DATA_DIR / "nav.csv"

    # 读取现有数据
    rows = []
    if nav_file.exists():
        with open(nav_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

    # 检查今天是否已记录
    for row in rows:
        if row["date"] == today:
            row["nav"] = str(int(total))
            break
    else:
        # 计算变化
        change = ""
        change_pct = ""
        if rows:
            last_nav = float(rows[-1]["nav"])
            change = int(total - last_nav)
            change_pct = f"{(total - last_nav) / last_nav * 100:.2f}"

        rows.append({
            "date": today,
            "nav": str(int(total)),
            "change": str(change) if change else "",
            "change_pct": change_pct,
        })

    # 保存
    with open(nav_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "nav", "change", "change_pct"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"净值已记录: {today} = ${total:,.0f}")


def main():
    parser = argparse.ArgumentParser(description="投资组合更新脚本")
    parser.add_argument("--prices", action="store_true", help="更新 crypto 价格")
    parser.add_argument("--nav", action="store_true", help="记录今日净值")
    args = parser.parse_args()

    # 读取持仓和价格（分离存储）
    holdings = load_holdings()
    prices = load_prices()

    # 更新价格
    if args.prices:
        prices, _ = update_prices_data(prices)
        save_prices(prices)
        # 检查交易计划触发
        check_and_alert_triggers(holdings, prices)

    # 合并持仓和价格
    holdings = merge_holdings_prices(holdings, prices)

    # 计算统计
    stats = calculate_stats(holdings)

    # 生成看板
    generate_dashboard(stats)

    # 记录净值
    if args.nav:
        update_nav(stats["total"])

    print(f"\n总市值: ${stats['total']:,.0f}")


if __name__ == "__main__":
    main()
