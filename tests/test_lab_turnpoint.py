import lab_turnpoint as L

def test_state_names():
    assert [L.state(1, 1), L.state(1, -1), L.state(-1, -1), L.state(-1, 1)] == ["Bull", "Correction", "Bear", "Rebound"]

def test_monthly_state_uses_only_earlier_months():
    days = [f"{2020 + m // 12}-{m % 12 + 1:02d}-28" for m in range(16)]
    closes = [100 + m for m in range(16)]
    a = L.monthly_states(days, closes)
    assert min(a) == days[13] and a[days[13]] == "Bull"
    closes[13] = 1.0                      # the current month's own close must not matter
    assert L.monthly_states(days, closes)[days[13]] == "Bull"
    closes[13] = 111.0                    # a small down month: next month sees fast down, slow still up
    assert L.monthly_states(days, closes)[days[14]] == "Correction"

def test_daily_state():
    d = ["a", "b", "c", "d"]
    assert L.daily_states(d, [10, 12, 14, 13], slow=3, fast=1) == {"d": "Correction"}

def test_tilt4_clips():
    base = [{"t": "x", "pnl_pct": 2.0}]
    assert L.tilt4(base, [{"t": "x", "pnl_pct": 3.0}], {"x": "Bull"})[0]["pnl_pct"] == 3.0
    assert L.tilt4(base, [{"t": "x", "pnl_pct": 1.0}], {"x": "Bear"})[0]["pnl_pct"] == 1.0
