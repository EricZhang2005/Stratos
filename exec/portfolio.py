from dataclasses import dataclass

@dataclass
class Equity:
    cash: float
    positions_value: float
    @property
    def total(self) -> float:
        return self.cash + self.positions_value

class Sizer:
    def __init__(self, per_trade_risk_bps: float = 25):
        self.per_trade_risk_bps = per_trade_risk_bps

    def shares_by_risk(self, equity: float, entry: float, stop: float) -> int:
        risk_amt = equity * (self.per_trade_risk_bps / 10000)
        per_share_risk = max(1e-6, abs(entry - stop))
        qty = int(risk_amt / per_share_risk)
        return max(qty, 0)