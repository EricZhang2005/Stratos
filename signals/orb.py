import pandas as pd
from core.events import Signal
from .base import Strategy
from core.utils import atr

class ORB(Strategy):
    def __init__(self, orb_minutes: int = 30, min_atr_pct: float = 0.4, take_profit_rr: float = 1.5):
        self.name = "ORB"; self.orb_minutes = orb_minutes
        self.min_atr_pct = min_atr_pct; self.take_profit_rr = take_profit_rr

    def on_history(self, df: pd.DataFrame) -> None:
        df['atr'] = atr(df, 14)

    def on_bar(self, df: pd.DataFrame) -> list[Signal]:
        sigs = []
        if len(df) < self.orb_minutes + 1: return sigs
        orb = df.iloc[: self.orb_minutes]
        high, low = orb['high'].max(), orb['low'].min()
        last = df.iloc[-1]; rng = high - low
        if rng <= 0: return sigs
        atrv = last.get('atr', None)
        if atrv is not None and (atrv / last['close']) * 100 < self.min_atr_pct: return sigs
        if last['close'] > high and last['low'] <= high:
            stop = low; tp = last['close'] + self.take_profit_rr * (last['close'] - stop)
            sigs.append(Signal(symbol=last['symbol'], direction="LONG", entry=float(last['close']),
                               stop=float(stop), take=float(tp), strategy=self.name))
        if last['close'] < low and last['high'] >= low:
            stop = high; tp = last['close'] - self.take_profit_rr * (stop - last['close'])
            sigs.append(Signal(symbol=last['symbol'], direction="SHORT", entry=float(last['close']),
                               stop=float(stop), take=float(tp), strategy=self.name))
        return sigs