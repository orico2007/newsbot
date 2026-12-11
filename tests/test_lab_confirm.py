import lab_confirm as L

def bars(c, o=None, dates=None):
    n = len(c)
    return {"c": c, "o": o or c, "h": [x + 1 for x in c], "l": [x - 1 for x in c], "atr": [2.0] * n,
            "t": dates or ["2025-01-%02d" % (i + 1) for i in range(n)]}

def test_confirm_day_is_first_match_after_signal_inside_window():
    A = bars([10, 9, 8, 9, 10])
    assert L.confirm_day(A, 0, L.up, 3) == 3
    assert L.confirm_day(A, 0, L.up, 2) is None
    assert L.confirm_day(A, 0, L.down, 3) == 1
    assert L.confirm_day(A, 4, L.always, 1) is None   # no later bar yet

def test_delayed_enters_at_confirmation_close_and_keeps_size():
    A = {"AAA": bars([10, 9, 10, 13, 13])}
    T = [dict(sym="AAA", _i=0, _m=0.5, score=1)]
    x, = L.delayed(A, T, L.up, 3)
    assert x["t"] == A["AAA"]["t"][2] and x["t_exit"] == A["AAA"]["t"][3] and x["score"] == 1
    assert abs(x["pnl_pct"] - 0.5 * (13 * (1 - L.sim.__globals__["SLIP"] / 100) / (10 * (1 + L.sim.__globals__["SLIP"] / 100)) - 1) * 100) < 1e-9

def test_no_confirmation_means_no_trade_and_2026_stays_sealed():
    T = [dict(sym="AAA", _i=0, _m=1.0)]
    assert L.delayed({"AAA": bars([10, 9, 8, 7, 6])}, T, L.up, 3) == []
    A = bars([10, 11, 12, 13], dates=["2025-12-31", "2026-01-02", "2026-01-05", "2026-01-06"])
    assert L.delayed({"AAA": A}, T, L.up, 3) == []
