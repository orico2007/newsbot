import pytest
from lab_volvol import sd, volvol

def _series(rets, start=100.0):
    c = [start]
    for r in rets: c.append(c[-1] * (1 + r))
    return c

def test_sd():
    assert sd([1, 2, 3]) == pytest.approx(1.0)
    assert sd([5]) is None

def test_volvol_constant_vol_is_zero_and_signal_day_excluded():
    c = _series([0.01, -0.01] * 80)  # constant 20d vol
    i = len(c) - 1
    assert volvol(c, i) == pytest.approx(0.0, abs=1e-9)
    c2 = c[:-1] + [c[-2] * 0.5]  # crash on the signal bar is not seen
    assert volvol(c2, i) == pytest.approx(0.0, abs=1e-9)

def test_volvol_regime_shift_positive_and_needs_history():
    c = _series([0.005, -0.005] * 50 + [0.03, -0.03] * 30)
    assert volvol(c, len(c) - 1) > 0.3
    assert volvol(c, 100) is None
    assert volvol(c, None) is None
