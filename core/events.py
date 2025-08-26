from pydantic import BaseModel
from typing import Optional

class Bar(BaseModel):
    ts: int          # epoch ms
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: int

class Signal(BaseModel):
    symbol: str
    direction: str   # "LONG" or "SHORT"
    entry: float
    stop: float
    take: Optional[float] = None
    strategy: str = "GEN"