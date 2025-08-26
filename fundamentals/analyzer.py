from __future__ import annotations
from typing import Dict
from adapters.webull_fundamentals import WebullFundamentals
import yaml
from pathlib import Path

def repo_root() -> Path:
    # /app/fundamentals/analyzer.py -> /app
    return Path(__file__).resolve().parents[1]

def load_yaml_any(*relative_candidates: str):
    root = repo_root()  # <-- was root = repo_root().parent (wrong)
    for rel in relative_candidates:
        p = root / rel
        if p.exists():
            return yaml.safe_load(p.read_text())
    raise FileNotFoundError(f"None of these files exist: {relative_candidates}")

class ValuationAnalyzer:
    def __init__(self):
        cfg = load_yaml_any("configs/scoring.yaml", "configs/scoring.yml")
        self.thresholds = cfg.get('valuation', {})
        self.f = WebullFundamentals()

    def snapshot(self, symbol: str) -> Dict:
        s = self.f.snapshot(symbol)
        pe_t = self.thresholds.get('pe_threshold', 18)
        fcf_min = self.thresholds.get('fcf_yield_min', 3.0)
        dte_max = self.thresholds.get('debt_to_equity_max', 1.5)
        undervalued = (
            (s.get('pe') or pe_t) <= pe_t and
            (s.get('fcf_yield') or 0) >= fcf_min and
            (s.get('debt_to_equity') or dte_max) <= dte_max
        )
        s['undervalued'] = bool(undervalued)
        return s