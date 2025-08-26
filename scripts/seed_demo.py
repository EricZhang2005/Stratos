#!/usr/bin/env python3
"""
Seed local demo data so the dashboard shows real values.

Creates:
  _data/{SYMBOL}_1m.parquet         # 5 trading days of 1m bars (synthetic)
  _news/{SYMBOL}.csv                # headlines with timestamps + symbols
  _fundamentals/{SYMBOL}.csv        # simple valuation metrics

Symbols come from universe/industries.(yaml|yml)
"""
from __future__ import annotations
import os, csv, random
from pathlib import Path
from datetime import datetime, timedelta, time
import yaml
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"
NEWS = ROOT / "_news"
FUNDS = ROOT / "_fundamentals"
UNIVERSE = None
for p in [ROOT/"universe/industries.yaml", ROOT/"universe/industries.yml"]:
    if p.exists():
        UNIVERSE = yaml.safe_load(p.read_text())
        break
if UNIVERSE is None:
    raise SystemExit("universe/industries.yaml|yml not found")

def trading_minutes(last_days:int=5):
    # generate last N business days between 09:30-16:00 NY time
    now = datetime.utcnow()
    days = []
    d = now.date()
    while len(days) < last_days:
        d -= timedelta(days=1)
        if d.weekday() < 5:  # Mon-Fri
            days.append(d)
    days = sorted(days)
    stamps = []
    for day in days:
        t = datetime.combine(day, time(13,30))  # 09:30 ET ~ 13:30 UTC (approx)
        for _ in range(390):
            stamps.append(t)
            t += timedelta(minutes=1)
    return stamps

def synth_prices(n:int, start:float=100.0, vol_bp:float=40.0):
    # simple geometric RW in bps
    rets = np.random.normal(loc=0, scale=vol_bp/10000.0, size=n)
    px = [start]
    for r in rets:
        px.append(px[-1]* (1+r))
    px = px[1:]
    close = np.array(px)
    high = close*(1 + np.random.uniform(0.0, 0.002, size=n))
    low  = close*(1 - np.random.uniform(0.0, 0.002, size=n))
    open_ = (close + np.append([close[0]], close[:-1]))/2
    vol = np.random.randint(500, 5000, size=n)
    return open_, high, low, close, vol

def seed_bars(symbol:str, minutes:list[datetime]):
    start = random.uniform(20, 300)
    o,h,l,c,v = synth_prices(len(minutes), start=start, vol_bp=random.choice([25,35,45]))
    df = pd.DataFrame({
        "timestamp": pd.to_datetime(minutes),
        "open": o, "high": h, "low": l, "close": c, "volume": v
    })
    DATA.mkdir(exist_ok=True)
    df.to_parquet(DATA/f"{symbol}_1m.parquet", index=False)

def seed_news(symbol:str):
    NEWS.mkdir(exist_ok=True)
    p = NEWS/f"{symbol}.csv"
    rows = []
    now = datetime.utcnow()
    titles_pos = [
        f"{symbol} beats expectations; outlook raised",
        f"{symbol} secures major contract win",
        f"Analyst upgrades {symbol} citing strong momentum",
    ]
    titles_neg = [
        f"{symbol} faces supply chain headwinds",
        f"{symbol} guidance trimmed amid macro concerns",
        f"Regulatory overhang weighs on {symbol}",
    ]
    for i in range(6):
        ts = (now - timedelta(minutes=30*i)).isoformat()
        title = random.choice(titles_pos if i%2==0 else titles_neg)
        rows.append({"timestamp": ts, "source":"DemoWire", "title": title, "url":"https://example.com"})
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["timestamp","source","title","url"])
        w.writeheader(); w.writerows(rows)

def seed_fundamentals(symbol:str):
    FUNDS.mkdir(exist_ok=True)
    p = FUNDS/f"{symbol}.csv"
    # Make some obviously “undervalued” and some “fair/expensive”
    pe = round(random.uniform(10, 30), 1)
    ev_ebitda = round(random.uniform(6, 18), 1)
    fcf_yield = round(random.uniform(1.0, 6.0), 2)
    dte = round(random.uniform(0.2, 2.2), 2)
    rows = [
        ("pe", pe),
        ("ev/ebitda", ev_ebitda),
        ("fcf_yield", fcf_yield),
        ("debt_to_equity", dte),
    ]
    with p.open("w", newline="") as f:
        w = csv.writer(f); w.writerows(rows)

def main():
    minutes = trading_minutes(5)
    symbols = sorted({s for lst in UNIVERSE.values() for s in lst})
    for s in symbols:
        seed_bars(s, minutes)
        seed_news(s)
        seed_fundamentals(s)
    print(f"Seeded {len(symbols)} symbols with bars, news, and fundamentals.")

if __name__ == "__main__":
    main()