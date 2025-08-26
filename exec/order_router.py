from typing import Optional
from adapters.broker_base import BrokerBase

class OrderRouter:
    def __init__(self, broker: BrokerBase):
        self.broker = broker

    async def submit_bracket(self, symbol: str, side: str, qty: int,
                             entry_price: Optional[float], stop: float, take: Optional[float] = None,
                             tif: str = "DAY") -> str:
        order_id = await self.broker.place_order(symbol, side, qty,
                                                 order_type="LMT" if entry_price else "MKT",
                                                 price=entry_price, tif=tif)
        legs = []
        if stop:
            legs.append({"side": "SELL" if side == "BUY" else "BUY",
                         "order_type": "STP", "stop_price": round(stop, 2), "quantity": qty})
        if take:
            legs.append({"side": "SELL" if side == "BUY" else "BUY",
                         "order_type": "LMT", "price": round(take, 2), "quantity": qty})
        if legs:
            await self.broker.place_oco(order_id, legs)
        return order_id