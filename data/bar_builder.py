import pandas as pd
from core.events import Bar

def to_bar(ts: int, symbol: str, o: float, h: float, l: float, c: float, v: int) -> Bar:
    return Bar(ts=ts, symbol=symbol, open=o, high=h, low=l, close=c, volume=v)

def resample_ticks_to_1m(df_ticks: pd.DataFrame) -> pd.DataFrame:
    g = df_ticks.copy()
    g['ts'] = pd.to_datetime(g['ts'], unit='ms')
    o = g.set_index('ts').resample('1min').agg(
        open=('price','first'), high=('price','max'), low=('price','min'),
        close=('price','last'), volume=('size','sum')
    ).dropna()
    o = o.reset_index().rename(columns={'ts':'timestamp'})
    return o