from dataclasses import dataclass

@dataclass
class Limits:
    max_daily_loss_bps: float
    pdt_equity_threshold: float
    daily_max_daytrades: int

    def check_daily_loss(self, start_equity: float, current_equity: float) -> bool:
        loss = (start_equity - current_equity) / start_equity * 10000
        return loss >= self.max_daily_loss_bps

    def check_pdt(self, equity: float, daytrades_today: int) -> bool:
        return equity < self.pdt_equity_threshold and daytrades_today >= self.daily_max_daytrades