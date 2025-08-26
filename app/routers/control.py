from fastapi import APIRouter
import yaml
from pathlib import Path

router = APIRouter(prefix="/api", tags=["control"])

def repo_root() -> Path:
    # /app/app/routers/control.py -> /app
    return Path(__file__).resolve().parents[2]

def load_yaml_any(*relative_candidates: str):
    root = repo_root()
    for rel in relative_candidates:
        p = root / rel
        if p.exists():
            return yaml.safe_load(p.read_text())
    raise FileNotFoundError(f"None of these files exist: {relative_candidates}")

@router.get("/industries")
async def industries():
    d = load_yaml_any("universe/industries.yaml", "universe/industries.yml")
    return {"industries": list(d.keys())}

@router.get("/symbols/{industry}")
async def symbols(industry: str):
    d = load_yaml_any("universe/industries.yaml", "universe/industries.yml")
    return {"symbols": d.get(industry, [])}

@router.get("/strategies")
async def strategies():
    cfg = load_yaml_any("configs/strategies.yaml", "configs/strategies.yml")
    return {"strategies": [k for k, v in cfg.items() if v.get("enabled", True)]}