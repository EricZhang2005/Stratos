from pydantic import BaseModel
from typing import Optional

class Position(BaseModel):
    symbol: str
    qty: int
    avg_price: float

class OrderRequest(BaseModel):
    symbol: str
    side: str  # BUY/SELL
    qty: int
    order_type: str = "MKT"
    price: Optional[float] = None
    tif: str = "DAY"