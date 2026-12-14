import lab_atrext as L

def A_of(c, atr=1.0, s50=10.0, s200=5.0):
    n = len(c)
    return {"t": [f"d{i:04}" for i in range(n)], "c": c, "atr": [atr] * n, "s50": [s50] * n, "s200": [s200] * n}

def test_signal_is_the_first_close_beyond_the_band_and_needs_a_full_horizon():
    c = [11.0] * 230; c[215] = c[216] = 16.0; c[228] = 16.0
    T = L.signals({"X": A_of(c)}, 5, 10)
    assert [(t["i"], t["te"]) for t in T] == [(215, "d0225")]          # 216 is not "first"; 228 has no 10-day horizon
    assert T[0]["pnl_pct"] == L.fwd(A_of(c), 215, 10) and T[0]["R"] == T[0]["pnl_pct"] / 10

def test_fwd_charges_slippage_both_sides():
    assert round(L.fwd(A_of([10.0, 10.0]), 0, 1), 3) == -0.1
    assert L.fwd(A_of([10.0, 10.0]), 1, 1) is None

def test_day_means_and_excess():
    AS = {f"S{k}": A_of([11.0] * 210 + [11.0, 11.0 + k]) for k in range(5)}
    D = L.day_means(AS, 1, L.uptrend)
    d = "d0210"
    assert round(D[d], 4) == round(sum(L.fwd(A, 210, 1) for A in AS.values()) / 5, 4)
    assert L.with_excess([{"t": d, "pnl_pct": D[d] + 2}, {"t": "none", "pnl_pct": 1}], D) == [{"t": d, "pnl_pct": D[d] + 2, "ex": 2.0}]

def test_mtm_marks_open_positions_daily():
    AS = {"X": A_of([10.0, 5.0, 10.0, 10.0])}
    ret, dd = L.mtm(AS, [{"sym": "X", "t": "d0000", "t_exit": "d0003", "pnl_pct": 0.0}], size=0.5)
    assert (ret, dd) == (0.0, 25.0)                                    # closed-trade accounting would show no drawdown
