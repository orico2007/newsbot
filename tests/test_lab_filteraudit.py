import random
import lab_filteraudit as A

def good(**kw):
    a = dict(trend_good=True, gate_good=True, breadth=0.12, vol=2.0, z=-1.8)
    a.update(kw)
    return a

def test_live_filters_and_switching_one_off():
    assert A.passes(A.LIVE, **good())
    for key, fact in (("trend", dict(trend_good=False)), ("gate", dict(gate_good=False)), ("breadth", dict(breadth=0.09)),
                      ("vol", dict(vol=1.7)), ("z", dict(z=-1.5))):
        assert not A.passes(A.LIVE, **good(**fact))
        assert A.passes(dict(A.LIVE, **{key: None}), **good(**fact))
    assert not A.passes(A.LIVE, **good(vol=None))

def test_draw_whole_days_keeps_days_together():
    pool = [dict(t=f"d{i // 3}", k=i) for i in range(12)]
    assert len(A.draw(pool, 5, False, random.Random(1))) == 5
    got = A.draw(pool, 5, True, random.Random(1))
    assert len(got) == 6
    for d in {t["t"] for t in got}:
        assert sum(t["t"] == d for t in got) == 3

def test_percentile_mult_and_sized():
    assert A.percentile(2, [1, 1, 3, 4]) == 50.0
    assert A.mult([True, True, True]) == 1.5
    assert A.mult([False, False, False]) == 0.5
    assert A.mult([True]) == 1.25
    T = [dict(t="a", pnl_pct=2.0)]
    assert A.sized(T, {"a": 0.75})[0]["pnl_pct"] == 1.5 and T[0]["pnl_pct"] == 2.0
