import pytest
from lab_adx import adx_series, eff_ratio

def test_adx_strong_trend_is_high_and_chop_is_low():
    n = 80
    c = [100 + k for k in range(n)]; h = [x + 0.5 for x in c]; l = [x - 0.5 for x in c]
    a = adx_series(h, l, c)
    assert a[26] is None and a[27] is not None
    assert a[-1] > 90
    c2 = [100 + (1 if k % 2 else -1) for k in range(n)]; h2 = [x + 0.5 for x in c2]; l2 = [x - 0.5 for x in c2]
    assert adx_series(h2, l2, c2)[-1] < 20

def test_adx_short_series_all_none():
    assert adx_series([1] * 10, [1] * 10, [1] * 10) == [None] * 10

def test_eff_ratio():
    c = list(range(30))
    assert eff_ratio(c, 29) == pytest.approx(1.0)
    z = [100 + (1 if k % 2 else 0) for k in range(30)]
    assert eff_ratio(z, 29) == pytest.approx(0.0)  # pure chop: no net move
    z2 = z[:29] + [z[28] + 2]  # last step a +2 jump: net +1 vs z[9]=101, path 19+2
    assert eff_ratio(z2, 29) == pytest.approx(1 / 21)
    assert eff_ratio(c, 10) is None and eff_ratio(c, None) is None
