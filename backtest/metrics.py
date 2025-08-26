import pandas as pd

def equity_metrics(equity_curve: pd.Series) -> dict:
    ret = equity_curve.pct_change().fillna(0)
    sharpe = (ret.mean() / (ret.std() + 1e-9)) * (252**0.5)
    dd = (equity_curve / equity_curve.cummax() - 1).min()
    return {"final": float(equity_curve.iloc[-1]), "sharpe": float(sharpe), "max_dd": float(dd)}