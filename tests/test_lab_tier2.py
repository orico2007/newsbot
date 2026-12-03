import lab_tier2 as L

def sig(**kw):
    return dict(dict(s5200=True, gate=True, z=-2.0, vol=2.0, breadth=0.2), **kw)

def test_tiers():
    assert L.tier(sig()) == 1
    assert L.tier(sig(z=-1.2)) == 2                      # near miss on one filter
    assert L.tier(sig(z=-0.5)) == 0                      # too far for the bounded tier
    assert L.tier(sig(z=-0.5), bounded=False) == 2
    assert L.tier(sig(z=-1.2, vol=1.5)) == 0             # two misses
    assert L.tier(sig(vol=None)) == 0
    assert L.tier(sig(breadth=0.07), only="z") == 0
    assert L.tier(sig(breadth=0.07), only="breadth") == 2
    assert L.tier(sig(s5200=False)) == 0 and L.tier(sig(gate=False)) == 0

def test_book_sizes_and_priority():
    t = dict(sym="X", t="2021-01-04", raw=2.0, R0=0.5, w=1.25, score=3, pnl_pct=2.0)
    a, b = L.book([t], [dict(t, w=1.5)], 0.3)
    assert a["tier"] == 1 and a["pnl_pct"] == 2.5 and a["score"] == 1003
    assert b["tier"] == 2 and abs(b["pnl_pct"] - 0.6) < 1e-9 and b["score"] == 3   # tier 2 gets no market-state tilt
    assert L.book([t], [], 0, 2.0)[0]["w"] == 2.5
