import lab_uooverlap as L

def test_rsi_all_up_is_100_and_warmup_none():
    r = L.rsi([float(i) for i in range(1, 40)])
    assert r[5] is None and r[20] == 100

def test_rsi_mixed_between_0_and_100():
    c = [10, 11, 10.5, 11.5, 11, 12, 11.2, 12.5, 12, 13, 12.1, 13.5, 13, 14, 13.2, 14.5]
    r = L.rsi(c)
    assert 0 < r[-1] < 100
