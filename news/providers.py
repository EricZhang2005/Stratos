from __future__ import annotations
from pathlib import Path
from typing import List
import csv
import os

try:
    import yfinance as yf  # type: ignore
except Exception:
    yf = None
try:
    import feedparser  # type: ignore
except Exception:
    feedparser = None

NEWS_DIR = Path("_news"); NEWS_DIR.mkdir(parents=True, exist_ok=True)

def get_industry_search_terms(industry: str) -> List[str]:
    """Get better search terms for industries instead of just ticker symbols."""
    search_terms = {
        "robotics": ["robotics", "artificial intelligence", "AI", "automation", "machine learning"],
        "pharma": ["pharmaceutical", "biotech", "drug development", "medicine"],
        "energy": ["energy", "oil", "gas", "renewable energy", "fossil fuels"],
        "biotech": ["biotechnology", "biotech", "genetics", "pharmaceutical"],
        "oil_gas_majors": ["oil", "gas", "energy", "petroleum", "Exxon", "Chevron"],
        "etfs_mixed": ["ETF", "exchange traded fund", "investment"]
    }
    return search_terms.get(industry, [])

def fetch_and_store_news(symbols: List[str], limit: int = 20, industry: str = None) -> None:
    """Fetch latest news via yfinance and write to _news/{SYMBOL}.csv.

    Falls back to RSS if APIs are unavailable.
    """
    newsapi_key = os.environ.get("NEWSAPI_KEY")
    
    # Get better search terms for the industry
    search_terms = get_industry_search_terms(industry) if industry else []
    
    for sym in symbols:
        try:
            p = NEWS_DIR / f"{sym}.csv"
            rows: List[List[str]] = []
            from datetime import datetime, timezone

            # Prefer NewsAPI if key provided
            if newsapi_key:
                import requests  # type: ignore
                
                # Use industry search terms if available, otherwise fall back to symbol
                query_terms = search_terms if search_terms else [sym]
                query = " OR ".join(query_terms)
                
                r = requests.get(
                    "https://newsapi.org/v2/everything",
                    params={
                        "q": query,
                        "language": "en",
                        "sortBy": "publishedAt",
                        "pageSize": str(limit),
                        "apiKey": newsapi_key,
                    },
                    timeout=10,
                )
                if r.ok:
                    data = r.json()
                    # Check for rate limit error
                    if data.get("status") == "error" and data.get("code") == "rateLimited":
                        print(f"NewsAPI rate limited for {sym}, falling back to RSS")
                        rows = []  # Clear any partial results
                    else:
                        for a in data.get("articles", [])[:limit]:
                            title = (a.get("title") or "").strip()
                            link = (a.get("url") or "").strip()
                            src = ((a.get("source") or {}).get("name") or "").strip()
                            iso = (a.get("publishedAt") or datetime.now(timezone.utc).isoformat())
                            if title and link:
                                rows.append([iso, src, title, link])

            # Fallback: yfinance
            if not rows and yf is not None:
                t = yf.Ticker(sym)
                items = t.news or []
                for it in items[:limit]:
                    ts_val = it.get("providerPublishTime")
                    try:
                        ts = int(ts_val) if ts_val is not None else 0
                    except Exception:
                        ts = 0
                    if ts <= 0:
                        iso = datetime.now(timezone.utc).isoformat()
                    else:
                        iso = datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
                    title = (it.get("title") or "").strip()
                    link = (it.get("link") or "").strip()
                    src = (it.get("publisher") or it.get("source") or "").strip()
                    if title and link:
                        rows.append([iso, src, title, link])
            # write header + rows
            with p.open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["timestamp","source","title","url"])  # header
                w.writerows(rows)
            # If still empty, try RSS fallback
            if not rows and feedparser is not None:
                rss = feedparser.parse(f"https://news.google.com/rss/search?q={sym}%20stock&hl=en-US&gl=US&ceid=US:en")
                rows2: List[List[str]] = []
                from datetime import datetime, timezone
                for e in rss.entries[:limit]:
                    title = getattr(e, 'title', '')
                    link = getattr(e, 'link', '')
                    src = getattr(e, 'source', {}).get('title', '') if hasattr(e, 'source') else ''
                    published = getattr(e, 'published_parsed', None)
                    if published is not None:
                        ts = datetime(*published[:6], tzinfo=timezone.utc).isoformat()
                    else:
                        ts = datetime.now(timezone.utc).isoformat()
                    if title and link:
                        rows2.append([ts, src, title, link])
                if rows2:
                    with p.open("w", newline="") as f:
                        w = csv.writer(f)
                        w.writerow(["timestamp","source","title","url"])  # header
                        w.writerows(rows2)
        except Exception:
            continue