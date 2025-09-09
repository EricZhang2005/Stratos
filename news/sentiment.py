from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict
import csv
from datetime import datetime, timedelta, timezone
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

@dataclass
class Headline:
    timestamp: datetime
    source: str
    title: str
    url: str
    symbol: str
    sentiment: float

class SentimentEngine:
    def __init__(self, lookback_minutes: int = 480):
        self.lookback = timedelta(minutes=lookback_minutes)
        self.analyzer = SentimentIntensityAnalyzer()

    def _load_local_csv(self, symbol: str) -> List[Headline]:
        out: List[Headline] = []
        p = Path("_news")/f"{symbol}.csv"
        if not p.exists(): return out
        now = datetime.now(timezone.utc)
        with p.open() as f:
            r = csv.DictReader(f)
            for row in r:
                try:
                    ts_raw = row.get('timestamp','')
                    if ts_raw.endswith('Z'):
                        ts_raw = ts_raw.replace('Z', '+00:00')
                    ts = datetime.fromisoformat(ts_raw)
                    if ts.tzinfo is None:
                        ts = ts.replace(tzinfo=timezone.utc)
                except Exception: continue
                if now - ts > self.lookback: continue
                title = row['title']
                score = self.analyzer.polarity_scores(title)['compound']
                out.append(Headline(ts, row.get('source',''), title, row.get('url',''), symbol, score))
        return out

    def score_industry(self, industry: str, symbols: List[str]) -> Dict[str, float]:
        scores = []
        for s in symbols:
            hs = self._load_local_csv(s)
            if hs: scores += [h.sentiment for h in hs]
        if not scores: return {"mean": 0.0, "n": 0}
        import statistics as st
        return {"mean": float(st.fmean(scores)), "n": len(scores)}

    def latest(self, industry: str, symbols: List[str]) -> List[Dict]:
        items: List[Dict] = []
        for s in symbols:
            for h in self._load_local_csv(s):
                items.append({"timestamp": h.timestamp.isoformat(), "source": h.source,
                              "title": h.title, "url": h.url, "symbol": s, "sentiment": h.sentiment})
        items.sort(key=lambda x: x['timestamp'], reverse=True)
        return items