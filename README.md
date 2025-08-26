# Webull Day-Trading Engine

A modular, production-style day-trading engine with industry baskets, pluggable strategies (ORB, VWAP, Momentum), strict risk controls, an event-driven backtester, **news-driven industry momentum scoring**, **fundamental analysis (valuation flags)**, and a **FastAPI interactive dashboard**.

> ⚠️ Automated trading carries risk. Start in simulation. You’re responsible for compliance and losses.

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload  # Dashboard on http://localhost:8000
bash scripts/run_backtest.sh   # Optional: run a sim