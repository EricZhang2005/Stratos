from exec.portfolio import Sizer
def test_sizing_positive():
    s = Sizer(25)
    assert s.shares_by_risk(100000, 100, 98) > 0