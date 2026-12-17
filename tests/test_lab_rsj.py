import lab_rsj as R

def test_rsj_signs_bounds_and_history():
    assert R.rsj([1, 2, 3, 4], 3, 3) == 1.0
    assert R.rsj([4, 3, 2, 1], 3, 3) == -1.0
    assert R.rsj([5, 5, 5, 5], 3, 3) is None
    assert R.rsj([1, 2, 3], 2, 3) is None and R.rsj([1, 2, 3], None, 2) is None

def test_week_ends_takes_last_session_of_each_week():
    d = ["2026-01-02", "2026-01-05", "2026-01-09", "2026-01-12"]
    assert [i for _, i in R.week_ends(d)] == [0, 2, 3]

def test_spread_is_low_minus_high():
    rows = [(x, x, -x / 100) for x in range(10)]
    assert abs(R.spread(rows, 0) - 0.08) < 1e-12

def test_trade_stop_fills_at_gap_open():
    A = {"t": ["a", "b", "c"], "o": [100, 80, 90], "h": [101, 81, 91], "l": [99, 79, 89], "c": [100, 80, 90], "atr": [2.0, 2.0, 2.0]}
    r = R.trade(A, 0, 2)
    assert r["t_exit"] == "b" and r["pnl_pct"] < -19
