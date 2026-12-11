from lab_leaders import excess, pick, mtm_dd, corr

def test_excess_and_pick():
    assert round(excess(110, 100, 102, 100), 6) == 8
    c = [dict(s="a", v=1), dict(s="b", v=3), dict(s="c", v=2)]
    assert [x["s"] for x in pick(c, lambda x: x["v"], top=2)] == ["b", "c"]
    assert [x["s"] for x in pick(c, lambda x: x["v"], top=2, low=True)] == ["a", "c"]

def test_mtm_dd_sees_a_loss_that_is_recovered_before_exit():
    px = {"d1": 100, "d2": 80, "d3": 110}
    t = [dict(sym="A", t="d1", t_exit="d3", pnl_pct=10.0)]
    assert mtm_dd(t, lambda s, d: px[d], ["d1", "d2", "d3"], size_pct=10) == 2.0

def test_corr_needs_variation():
    assert corr({"a": 1}, {"a": 2}) is None
    assert corr({"a": 1, "b": 2, "c": 3, "d": 4}, {"a": 2, "b": 4, "c": 6, "d": 8}) == 1.0
