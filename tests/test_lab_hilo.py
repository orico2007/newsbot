import lab_hilo as H

def test_extremes_use_only_prior_closes():
    c = [5, 6, 7, 6, 8, 4, 5]
    assert H.extremes(c, look=3) == [0, 0, 0, 0, 1, -1, 0]

def test_hl_index_ratio_smoothing_and_quiet_day():
    days = [f"d{i}" for i in range(6)]
    AS = {"UP": dict(t=days, c=[1, 2, 3, 4, 5, 6]), "DN": dict(t=days, c=[9, 8, 7, 7.5, 7.6, 7.7])}
    h = H.hl_index(AS, smooth=1, look=2)
    assert h["d2"] == 50 and h["d3"] == 100                 # DN stops making lows
    assert min(H.hl_index(AS, smooth=2, look=2)) == "d3"    # needs a full smoothing window

def test_states_thresholds():
    h = {f"d{i}": v for i, v in enumerate([20, 40, 50, 29])}
    s = H.states(h, signal=2)
    assert s["d1"] == dict(bull=False, weak=False, rising=True)
    assert s["d2"]["bull"] and s["d3"]["weak"] and not s["d3"]["rising"]

def test_flag_drops_days_without_state_and_shift_rank_one_sided():
    S = {f"d{i:03}": dict(bull=True) for i in range(200)}
    T = [{"t": "d001", "pnl_pct": 1.0}, {"t": "x", "pnl_pct": 1.0}]
    assert [t["t"] for t in H.flag(T, S)] == ["d001"]
    assert H.shift_rank(H.flag(T, S), S, "bull") == (None, None)
