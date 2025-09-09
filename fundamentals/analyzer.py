from __future__ import annotations
from typing import Dict
from adapters.webull_fundamentals import WebullFundamentals
try:
    import yfinance as yf  # type: ignore
except Exception:
    yf = None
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
        # Try live via yfinance, fallback to CSV adapter
        live = {}
        if yf is not None:
            try:
                t = yf.Ticker(symbol)
                info = t.fast_info or {}
                # yfinance fast_info may not include valuation ratios; try .info as fallback
                meta = getattr(t, 'info', {}) or {}
                pe = meta.get('trailingPE') or meta.get('forwardPE')
                ev_ebitda = meta.get('enterpriseToEbitda')
                fcf_yield = None
                dte = meta.get('debtToEquity')
                live = {"pe": pe, "ev_ebitda": ev_ebitda, "fcf_yield": fcf_yield, "debt_to_equity": dte}
            except Exception:
                live = {}
        s = {**self.f.snapshot(symbol), **{k:v for k,v in live.items() if v is not None}}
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