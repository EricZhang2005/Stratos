from risk.limits import Limits
def test_loss_trip():
    L = Limits(max_daily_loss_bps=100, pdt_equity_threshold=25000, daily_max_daytrades=3)
    assert L.check_daily_loss(100000, 98500) is True