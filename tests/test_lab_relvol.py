import lab_relvol as L

def test_pct_rank_is_share_strictly_below():
    assert L.pct_rank(1.0, [1.0, 2.0, 3.0, 4.0]) == 0.0
    assert L.pct_rank(3.0, [1.0, 2.0, 3.0, 4.0]) == 0.5

def test_matched_threshold_keeps_n_largest():
    v = [0.1, 0.9, 0.5, 0.7]
    t = L.matched_threshold(v, 2)
    assert sum(x >= t for x in v) == 2
    assert L.matched_threshold(v, 10) == 0.1

def test_measures_swap_only_vol_and_keep_unknown_as_none():
    sig = [dict(sym="A", d="d1", vol=2.0), dict(sym="B", d="d2", vol=None)]
    M = L.measures(sig, {"d1": [1.0, 2.0, 3.0, 4.0]}, {"d1": 0.8})
    assert [M[k][0]["vol"] for k in ("abs", "rank", "x_median", "x_spy")] == [2.0, 0.25, 0.8, 2.5]
    assert all(M[k][1]["vol"] is None for k in M)
    assert sig[0]["vol"] == 2.0
