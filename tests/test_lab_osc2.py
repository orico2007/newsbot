import lab_osc2 as L

def test_measures_shape():
    n = 200
    c = [100 + (k % 7) + 0.1 * k for k in range(n)]
    A = {"o": [x - 0.3 for x in c], "h": [x + 1 for x in c], "l": [x - 1 for x in c], "c": c, "v": [1e6 + 1000 * (k % 5) for k in range(n)]}
    m = L.measures(A, 150)
    assert set(m) == set(L.NAMES) and 0 <= m["stochrsi"] <= 1
    assert L.measures(A, 10) is None
