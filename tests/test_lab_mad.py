import lab_mad as M

def test_mad_ratio():
    c = [10.0] * 179 + [20.0] * 21
    assert abs(M.mad(c, 199) - 20 / ((179 * 10 + 21 * 20) / 200)) < 1e-12
    assert M.mad(c, 198) is None

def test_select_top_bottom_and_sigma():
    v = {f"S{k:02d}": 1.0 + (k - 10) / 100 for k in range(21)}   # 0.90 .. 1.10, sigma ~0.06
    assert M.select(v, 0.1, None) == ["S20", "S19"]
    assert M.select(v, 0.1, 1.0, high=False) == ["S00", "S01"]
    assert M.select(v, 0.5, 1.0) == ["S20", "S19", "S18", "S17"]   # only >= 1 sigma above 1
