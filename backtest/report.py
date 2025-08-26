from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

class Reporter:
    def __init__(self, out_dir: str = "_reports"):
        self.dir = Path(out_dir); self.dir.mkdir(parents=True, exist_ok=True)

    def save_trades(self, df: pd.DataFrame, name: str):
        df.to_csv(self.dir / f"{name}_trades.csv", index=False)

    def save_equity_curve(self, equity: pd.Series, name: str):
        plt.figure(); equity.plot(); plt.title("Equity Curve")
        plt.savefig(self.dir / f"{name}_equity.png", dpi=150, bbox_inches='tight'); plt.close()

    def save_summary_html(self, metrics: dict, name: str):
        html = f"""
        <html><body>
        <h2>Backtest Summary</h2>
        <ul>
        <li>Final Equity: {metrics['final']:.2f}</li>
        <li>Sharpe: {metrics['sharpe']:.2f}</li>
        <li>Max Drawdown: {metrics['max_dd']:.2%}</li>
        </ul>
        </body></html>"""
        (self.dir / f"{name}_summary.html").write_text(html)