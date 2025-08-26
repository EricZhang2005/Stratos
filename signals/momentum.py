import pandas as pd
from core.events import Signal
from .base import Strategy
from core.utils import kama

class Momentum(Strategy):
    def __init__(self, kama_window: int = 20):
        self.name = "MOMENTUM"; self.kama_window = kama_window

    def on_history(self, df: pd.DataFrame) -> None:
        df['kama'] = kama(df['close'], self.kama_window)

    def on_bar(self, df: pd.DataFrame) -> list[Signal]:
        sigs = []
        if len(df) < self.kama_window + 2: return sigs
        last, prev = df.iloc[-1], df.iloc[-2]
        if last['close'] > last['kama'] and last['kama'] > prev['kama']:
            sigs.append(Signal(symbol=last['symbol'], direction="LONG", entry=float(last['close']),
                               stop=float(last['low']), take=None, strategy=self.name))
        elif last['close'] < last['kama'] and last['kama'] < prev['kama']:
            sigs.append(Signal(symbol=last['symbol'], direction="SHORT", entry=float(last['close']),
                               stop=float(last['high']), take=None, strategy=self.name))
        return sigs