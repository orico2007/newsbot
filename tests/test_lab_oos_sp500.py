import lab_oos_sp500 as L

def test_series_drops_missing_days():
    nan = float("nan")
    assert L.series(["a", "b", "c", "d"], [nan, 1.0, nan, 2.0]) == (["b", "d"], [1.0, 2.0])

def test_unseen_leaves_out_seen_and_coarse_years():
    assert L.unseen({"t": "1996-05-01"}) and L.unseen({"t": "2008-10-01"}) and L.unseen({"t": "2015-12-31"})
    assert not L.unseen({"t": "1993-01-04"}) and not L.unseen({"t": "2005-01-03"}) and not L.unseen({"t": "2021-01-04"})

def test_peer_score_is_minus_the_other_stocks_3d_return():
    d = [f"d{i:02}" for i in range(27)]
    AS = {s: {"t": d, "c": [100.0] * 26 + [last]} for s, last in (("A", 90.0), ("B", 100.0), ("C", 110.0), ("D", 120.0))}
    out = L.peer_scores(AS, {s: "x" for s in AS})
    assert abs(out[("A", "d26")] - -10.0) < 1e-9 and abs(out[("D", "d26")] - 0.0) < 1e-9
