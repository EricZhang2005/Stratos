import pandas as pd
from core.events import Signal
from .base import Strategy
from core.utils import vwap

class VWAPReversion(Strategy):
    def __init__(self, sigma: float = 2.0):
        self.name = "VWAP"; self.sigma = sigma

    def on_history(self, df: pd.DataFrame) -> None:
        df['vwap'] = vwap(df)
        df['ret'] = (df['close']/df['close'].shift(1) - 1).fillna(0)
        df['std'] = df['ret'].rolling(30).std().bfill()

    def on_bar(self, df: pd.DataFrame) -> list[Signal]:
        sigs = []; last = df.iloc[-1]
        if pd.isna(last['vwap']) or pd.isna(last['std']): return sigs
        dev = (last['close'] - last['vwap']) / (last['vwap'] + 1e-9)
        thresh = self.sigma * last['std']
        if dev > thresh:
            stop = float(last['high']); tp = float(last['vwap'])
            sigs.append(Signal(symbol=last['symbol'], direction="SHORT", entry=float(last['close']),
                               stop=stop, take=tp, strategy=self.name))
        elif dev < -thresh:
            stop = float(last['low']); tp = float(last['vwap'])
            sigs.append(Signal(symbol=last['symbol'], direction="LONG", entry=float(last['close']),
                               stop=stop, take=tp, strategy=self.name))
        return sigs