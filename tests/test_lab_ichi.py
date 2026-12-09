import lab_ichi

def test_ichi_none_when_short():
    assert lab_ichi.ichi([1]*10, [1]*10, [1]*10, 5) is None

def test_ichi_values():
    n = 60
    h = [11.0]*n; l = [9.0]*n; c = [10.0]*n
    c[-1] = 10.5; h[-1] = 11.0
    kj, sb = lab_ichi.ichi(h, l, c, n-1)
    assert kj > 0 and sb > 0
