import numpy as np
import pandas as pd

def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    h,l,c = df['high'], df['low'], df['close']
    tr = np.maximum(h-l, np.maximum(abs(h-c.shift(1)), abs(l-c.shift(1))))
    return tr.rolling(n).mean()

def vwap(df: pd.DataFrame) -> pd.Series:
    pv = (df['close']*df['volume']).cumsum()
    vv = df['volume'].cumsum().replace(0, np.nan)
    return pv / vv

def kama(series: pd.Series, n: int = 10) -> pd.Series:
    change = abs(series - series.shift(n))
    volatility = abs(series - series.shift(1)).rolling(n).sum()
    er = (change/volatility).replace([np.inf,-np.inf],0).fillna(0)
    fast = 2/(2+1); slow = 2/(30+1)
    sc = (er*(fast-slow)+slow)**2
    out = pd.Series(index=series.index, dtype=float)
    out.iloc[n] = series.iloc[:n+1].mean()
    for i in range(n+1,len(series)):
        out.iloc[i] = out.iloc[i-1] + sc.iloc[i]*(series.iloc[i]-out.iloc[i-1])
    return out.ffill()