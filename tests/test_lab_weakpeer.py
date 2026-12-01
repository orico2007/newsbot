import lab_weakpeer as W

def test_peer_mult():
    assert W.peer_mult(True, True) == 1.25
    assert W.peer_mult(False, True) == 0.75
    assert W.peer_mult(False, False) == 1.0   # no links: size unchanged

def test_combine_clips_the_total_multiplier():
    assert W.combine(1.5, True, True) == 1.5
    assert W.combine(0.5, False, True) == 0.5
    assert W.combine(1.5, True, True, clip=False) == 1.875
    assert W.combine(0.5, False, True, clip=False) == 0.375
    assert W.combine(0.9375, True, True) == 0.9375 * 1.25

def test_apply_scales_pnl_and_leaves_input_alone():
    flat = [dict(sym="A", t="2025-01-02", pnl_pct=2.0), dict(sym="B", t="2025-01-02", pnl_pct=-4.0)]
    keys = {("A", "2025-01-02"), ("B", "2025-01-02")}
    out = W.apply(flat, [1.0, 1.0], keys, {("A", "2025-01-02")})
    assert [t["pnl_pct"] for t in out] == [2.5, -3.0]
    assert [t["pnl_pct"] for t in flat] == [2.0, -4.0]
    assert [t["m"] for t in W.apply(flat, [1.2, 0.8], keys, None)] == [1.2, 0.8]
