from __future__ import annotations
from typing import Dict, List
import pandas as pd

from data.data_store import DataStore
from news.sentiment import SentimentEngine
from fundamentals.analyzer import ValuationAnalyzer


class IndustryScorer:
    """
    Compute a blended score per industry using:
      - momentum: average 20-min momentum across symbols, scaled to [-1, 1]
      - news: mean VADER sentiment in the recent window [-1, 1]
      - valuation: share of symbols flagged undervalued mapped to [-1, 1]

    Returns shape:
      { "ranks": [ {"industry": str, "score": float, "momentum": float,
                      "news": float, "valuation": float} ... ] }
    """

    def __init__(self, industries: Dict[str, List[str]]):
        self.industries = industries
        self.store = DataStore()
        self.sent = SentimentEngine()
        self.val = ValuationAnalyzer()

    def _momentum_for(self, symbols: List[str]) -> float:
        m: List[float] = []
        for s in symbols:
            try:
                df = self.store.load_bars(s)
                if len(df) < 21:  # need at least 21 rows
                    continue
                if not isinstance(df, pd.DataFrame):
                    continue
                close = df['close']
                ref = close.shift(20)
                pct = (close.iloc[-1] / ref.iloc[-1]) - 1.0
                # clip to +/-20% so outliers don't dominate, then scale to [-1,1]
                pct = float(max(min(pct, 0.2), -0.2)) / 0.2
                m.append(pct)
            except Exception:
                continue
        if not m:
            return 0.0
        return float(sum(m) / len(m))

    def _news_for(self, industry: str, symbols: List[str]) -> float:
        s = self.sent.score_industry(industry, symbols)
        return float(s.get('mean', 0.0))

    def _valuation_for(self, symbols: List[str]) -> float:
        if not symbols:
            return 0.0
        underval = 0
        total = 0
        for s in symbols:
            try:
                snap = self.val.snapshot(s)
                total += 1
                if snap.get('undervalued'):
                    underval += 1
            except Exception:
                continue
        if total == 0:
            return 0.0
        frac = underval / total  # 0..1
        return float(frac * 2 - 1)  # map to [-1,1]

    def rank(self) -> Dict[str, List[Dict]]:
        rows = []
        for ind, syms in self.industries.items():
            mom = self._momentum_for(syms)
            news = self._news_for(ind, syms)
            val = self._valuation_for(syms)
            # blend: heavier weight to momentum/news
            score = 0.4 * news + 0.4 * mom + 0.2 * val
            rows.append({
                "industry": ind,
                "score": float(score),
                "momentum": float(mom),
                "news": float(news),
                "valuation": float(val),
            })
        rows.sort(key=lambda r: r['score'], reverse=True)
        return {"ranks": rows}