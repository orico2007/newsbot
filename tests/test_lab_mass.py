import lab_mass as L

def test_measures_shape():
    n = 120
    c = [100 + (k % 7) for k in range(n)]
    A = {"o": [x - 0.3 for x in c], "h": [x + 1 for x in c], "l": [x - 1 for x in c], "c": c, "v": [1e6] * n}
    m = L.measures(A, 100)
    assert set(m) == {"massidx", "qstick", "eom"} and m["qstick"] > 0
    assert L.measures(A, 10) is None
