import lab_vortex as V

def test_vdiff_needs_history_and_excludes_signal_bar():
    n = 60
    h = [101.0 + (i % 3) for i in range(n)]; l = [99.0 + (i % 3) for i in range(n)]; c = [100.0 + (i % 3) for i in range(n)]
    assert V.vdiff(h, l, c, 5) is None and V.vdiff(h, l, c, None) is None
    h2 = list(h); h2[40] = 500.0
    assert V.vdiff(h, l, c, 40) == V.vdiff(h2, l, c, 40)

def test_vdiff_sign_follows_trend():
    up = [100.0 + i for i in range(40)]; dn = [200.0 - i for i in range(40)]
    assert V.vdiff([x + 1 for x in up], [x - 1 for x in up], up, 30) > 0
    assert V.vdiff([x + 1 for x in dn], [x - 1 for x in dn], dn, 30) < 0
