from __future__ import annotations
import pandas as pd
from pathlib import Path

class DataStore:
    def __init__(self, root: str = "./_data"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def save_bars(self, symbol: str, df: pd.DataFrame) -> None:
        p = self.root / f"{symbol}_1m.parquet"
        df.to_parquet(p, index=False)

    def load_bars(self, symbol: str) -> pd.DataFrame:
        p = self.root / f"{symbol}_1m.parquet"
        return pd.read_parquet(p)