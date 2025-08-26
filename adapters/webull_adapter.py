import os
from typing import Optional, Dict, Any
from .broker_base import BrokerBase

class WebullAdapter(BrokerBase):
    """Stub adapter. Replace TODOs with actual Webull SDK calls."""
    def __init__(self):
        self.app_key = os.getenv("WEBULL_APP_KEY", "")
        self.app_secret = os.getenv("WEBULL_APP_SECRET", "")
        self.account_id = os.getenv("WEBULL_ACCOUNT_ID", "")
        self.connected = False

    async def connect(self) -> None:
        if not (self.app_key and self.app_secret and self.account_id):
            raise RuntimeError("Missing Webull API credentials in environment")
        self.connected = True

    async def get_positions(self) -> dict:
        return {}

    async def get_cash(self) -> float:
        return 100000.0

    async def place_order(self, symbol: str, side: str, qty: int,
                          order_type: str = "MKT", price: Optional[float] = None,
                          tif: str = "DAY", client_tags: Optional[Dict[str, Any]] = None) -> str:
        return f"SIM-{symbol}-{side}-{qty}"

    async def place_oco(self, parent_order_id: str, legs: list[dict]) -> str:
        return f"SIM-OCO-{parent_order_id}"

    async def cancel_order(self, order_id: str) -> None:
        return None