import lab_tbill as L

def test_interest_only_on_cash_above_buffer():
    curve = [("2023-01-02", 100.0), ("2023-01-03", 100.0)]
    out = L.overlay(curve, {"2023-01-02": 40.0}, {}, buffer=0.1, yields={"2023": 3.65}, fee=0.0)
    assert abs(out[-1][1] - 100 * (1 + 0.5 * 0.0001)) < 1e-9

def test_no_interest_when_fully_invested_and_trading_costs_money():
    curve = [("2023-01-02", 100.0), ("2023-01-03", 100.0)]
    out = L.overlay(curve, {"2023-01-02": 100.0}, {"2023-01-03": 100.0}, buffer=0.0, half_spread_bp=1.0)
    assert abs(out[-1][1] - 99.99) < 1e-9

def test_yearly_returns_chain_across_years():
    y = L.yearly([("2021-12-30", 100.0), ("2021-12-31", 110.0), ("2022-01-03", 121.0)])
    assert y == {"2021": 10.0, "2022": 10.0}
