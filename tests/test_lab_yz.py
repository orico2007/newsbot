import lab_yz as L

def test_expanding_flags_use_only_the_past():
    v = list(range(30))
    f = L.expanding_flags(v, warm=5)
    assert f[:5] == [False] * 5 and all(f[5:])          # a rising series is always above its earlier median
    assert L.expanding_flags([1, 1, 1, 1, 1, 1, None, 0], warm=5)[-2:] == [False, False]

def test_measures_flat_bars_gap_share():
    n = 80
    c = [100 + (k % 2) for k in range(n)]
    A = {"o": list(c), "h": [x + 1 for x in c], "l": [x - 1 for x in c], "c": c}
    A["o"] = [c[k - 1] if k else c[0] for k in range(n)]   # open == previous close: no overnight gap
    m = L.measures(A, 70)
    assert m and m["gapshare"] < 1e-9
    assert L.measures(A, 10) is None
