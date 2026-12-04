import lab_rebal26 as M

def test_verdict_follows_the_preregistered_rule():
    assert M.verdict([1.0, 2.0], [0.5]) == "SURVIVES"
    assert M.verdict([0.5], [1.0]) == "DROP"
    assert M.verdict([1.0], [1.0]) == "DROP"
    assert M.verdict([], [1.0]) == "DROP"
    assert M.verdict([1.0], []) == "DROP"

def test_states_previous_close_is_lagged_one_day():
    same, prev = M.states(["a", "b", "c"], [-1.0, 1.0, -1.0])
    assert same == {"a": True, "b": False, "c": True}
    assert prev == {"b": True, "c": False}

def test_tilt_sizes_on_and_off():
    T = [{"t": "2026-01-02x", "pnl_pct": 4.0}, {"t": "2026-01-05x", "pnl_pct": 4.0}]
    out = M.tilt(T, {"2026-01-02": True, "2026-01-05": False})
    assert [t["pnl_pct"] for t in out] == [5.0, 3.0]
    assert T[0]["pnl_pct"] == 4.0

def test_gap_bootstrap_point_estimate():
    T = [{"t": "2026-01-02", "pnl_pct": 3.0}, {"t": "2026-01-05", "pnl_pct": 1.0}]
    g, lo, hi, share = M.gap_bootstrap(T, {"2026-01-02": True, "2026-01-05": False}, draws=50)
    assert g == 2.0 and lo == hi == 2.0 and share == 0
