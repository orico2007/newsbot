import lab_sectorrec as S

SEC = {"A": "x", "B": "y"}

def T(sym, t, te, p): return {"sym": sym, "t": t, "te": te, "pnl_pct": p, "R": p}

def test_record_uses_only_trades_closed_before_the_day():
    R = S.Record([T("A", "2020-01-02", "2020-01-10", 4.0), T("B", "2020-01-02", "2020-01-10", 0.0),
                  T("A", "2020-02-01", "2020-03-01", -10.0)], SEC)
    rel, ab = R.get("x", "2020-03-01", min_n=1)          # the trade closing that same day is not known yet
    assert (rel, ab) == (2.0, 4.0)
    assert R.get("x", "2020-01-10", min_n=1) == (None, None)

def test_record_window_and_min_count():
    R = S.Record([T("A", "2015-01-02", "2015-01-10", 4.0)], SEC)
    assert R.get("x", "2020-01-01", years=3, min_n=1) == (None, None)
    assert R.get("x", "2016-01-01", years=3, min_n=2) == (None, None)

def test_tilt_is_neutral_without_a_record():
    out = S.tilt([{"rel": None, "pnl_pct": 2.0, "R": 1.0}, {"rel": 1.0, "pnl_pct": 2.0, "R": 1.0}, {"rel": -1.0, "pnl_pct": 2.0, "R": 1.0}])
    assert [t["pnl_pct"] for t in out] == [2.0, 2.5, 1.5]

def test_clipped_stays_inside_live_size_limits_and_keeps_unknown_sectors():
    T = [{"pnl_pct": 3.0, "_flat": 2.0, "rel": 1.0}, {"pnl_pct": 1.0, "_flat": 2.0, "rel": -1.0}, {"pnl_pct": 3.0, "_flat": 2.0, "rel": None}]
    assert [t["pnl_pct"] for t in S.clipped(T)] == [3.0, 1.0, 3.0]
