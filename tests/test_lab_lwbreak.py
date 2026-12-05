import lab_lwbreak as L

def bars(n=10):
    return [100.0] * n, [102.0] * n, [100.0] * n, [101.0] * n   # o, h, l, c: range 2

def test_trigger_fill_and_exits():
    o, h, l, c = bars()
    assert abs(L.breakout(o, h, l, c, 8, slip=0) - (101 / 101 - 1) * 100) < 1e-9
    h[8] = 100.9
    assert L.breakout(o, h, l, c, 8, slip=0) is None          # high never reaches open + 1.0
    h[8] = 103; c[8] = 102.01; o[9] = 99.99
    assert abs(L.breakout(o, h, l, c, 8, slip=0) - 1.0) < 1e-9
    assert abs(L.breakout(o, h, l, c, 8, exit_="next_open", slip=0) + 1.0) < 1e-9
    assert L.breakout(o, h, l, c, 8, slip=0.05) < 1.0
    assert L.breakout(o, h, l, c, 9, exit_="next_open") is None

def test_level_uses_prior_day_only_and_atr_basis():
    o, h, l, c = bars()
    h[8] = 110; l[8] = 90                                     # today's range must not move today's level
    assert abs(L.breakout(o, h, l, c, 8, slip=0)) < 1e-9
    assert abs(L.breakout(o, h, l, c, 8, k=0.4, basis="atr5", slip=0) - (101 / 100.8 - 1) * 100) < 1e-9

def test_nr7():
    h = [2.0] * 8; l = [0.0] * 8
    h[6] = 1.0
    assert L.nr7(h, l, 7) and not L.nr7(h, l, 8) and not L.nr7(h, l, 6)
