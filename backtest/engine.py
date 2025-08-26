import argparse
from pathlib import Path
import pandas as pd
from data.data_store import DataStore
from data.stream_sim import SimStream
from signals.orb import ORB
from signals.vwap import VWAPReversion
from signals.momentum import Momentum
from exec.portfolio import Sizer
from exec.order_router import OrderRouter
from adapters.webull_adapter import WebullAdapter
from risk.limits import Limits
from backtest.report import Reporter
from backtest.metrics import equity_metrics
import yaml

STRAT_MAP = {"ORB": ORB, "VWAP": VWAPReversion, "MOMENTUM": Momentum}

class SimBroker(WebullAdapter):
    async def place_order(self, symbol, side, qty, order_type="MKT", price=None, tif="DAY", client_tags=None):
        return f"SIM-{symbol}-{side}-{qty}"
    async def place_oco(self, parent_order_id: str, legs: list[dict]):
        return f"SIM-OCO-{parent_order_id}"

def load_industry(name: str) -> list[str]:
    d = yaml.safe_load((Path("universe/industries.yaml").read_text()))
    if name not in d: raise SystemExit(f"Unknown industry: {name}")
    return d[name]

async def run(args):
    store = DataStore()
    symbols = load_industry(args.industry)
    data = {s: store.load_bars(s) for s in symbols}
    for s, df in data.items():
        assert set(['timestamp','open','high','low','close','volume']).issubset(df.columns)
        df['symbol'] = s
    stream = SimStream(data)

    history: dict[str, pd.DataFrame] = {s: pd.DataFrame(columns=['timestamp','open','high','low','close','volume','symbol']) for s in symbols}
    strategies = [STRAT_MAP[name]() for name in args.strategies]

    broker = SimBroker(); router = OrderRouter(broker)
    sizer = Sizer(per_trade_risk_bps=25)
    limits = Limits(max_daily_loss_bps=150, pdt_equity_threshold=25000, daily_max_daytrades=3)

    equity = args.initial_cash
    equity_series = []; trades = []

    async for bar in stream.bars(symbols):
        sym = bar.symbol
        df = history[sym]
        new_row = {
            'timestamp': pd.to_datetime(bar.ts, unit='ms'),
            'open': bar.open, 'high': bar.high, 'low': bar.low,
            'close': bar.close, 'volume': bar.volume, 'symbol': sym
        }
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        history[sym] = df
        for strat in strategies:
            if len(df) < 40: continue
            if 'init_'+strat.name not in df.attrs:
                strat.on_history(df.copy()); df.attrs['init_'+strat.name] = True
            sigs = strat.on_bar(df.copy())
            for sig in sigs:
                qty = sizer.shares_by_risk(equity, sig.entry, sig.stop)
                if qty <= 0: continue
                side = "BUY" if sig.direction == "LONG" else "SELL"
                order_id = await router.submit_bracket(sig.symbol, side, qty, entry_price=sig.entry,
                                                       stop=sig.stop, take=sig.take)
                pnl = (sig.take - sig.entry) * qty if sig.take is not None else 0
                equity += pnl
                trades.append({"ts": bar.ts, "symbol": sig.symbol, "side": side, "qty": qty,
                               "entry": sig.entry, "stop": sig.stop, "take": sig.take,
                               "strategy": sig.strategy, "pnl": pnl})
        equity_series.append(equity)

    ec = pd.Series(equity_series)
    metrics = equity_metrics(ec)
    rep = Reporter(); name = f"{args.industry}_{'-'.join(args.strategies)}"
    rep.save_trades(pd.DataFrame(trades), name)
    rep.save_equity_curve(ec, name)
    rep.save_summary_html(metrics, name)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--industry", type=str, default="robotics")
    ap.add_argument("--strategies", type=lambda s: s.split(','), default=["ORB","VWAP"])
    ap.add_argument("--start", type=str, default=None)
    ap.add_argument("--end", type=str, default=None)
    ap.add_argument("--initial-cash", type=float, default=100000)
    args = ap.parse_args()
    import asyncio
    asyncio.run(run(args))