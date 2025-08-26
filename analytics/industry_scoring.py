from fastapi import APIRouter
from pathlib import Path
import yaml
from analytics.industry_scoring import IndustryScorer
from news.sentiment import SentimentEngine
from fundamentals.analyzer import ValuationAnalyzer

router = APIRouter(prefix="/api/insights", tags=["insights"])

def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]

def load_yaml_any(*relative_candidates: str):
    root = repo_root()
    for rel in relative_candidates:
        p = root / rel
        if p.exists():
            return yaml.safe_load(p.read_text())
    raise FileNotFoundError(f"None of these files exist: {relative_candidates}")

@router.get('/industry-scores')
async def industry_scores():
    industries = load_yaml_any("universe/industries.yaml", "universe/industries.yml")
    scorer = IndustryScorer(industries)
    return scorer.rank()

@router.get('/news/{industry}')
async def news_by_industry(industry: str):
    inds = load_yaml_any("universe/industries.yaml", "universe/industries.yml")
    syms = inds.get(industry, [])
    sent = SentimentEngine()
    return {"items": sent.latest(industry, syms)}

@router.get('/valuation/{symbol}')
async def valuation(symbol: str):
    va = ValuationAnalyzer()
    return va.snapshot(symbol.upper())