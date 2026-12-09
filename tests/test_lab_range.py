import pytest
from lab_range import range_pos, weekly_rsi

def test_range_pos():
    h = [10] * 60; l = [0] * 60; c = [5] * 59 + [10]
    assert range_pos(h, l, c, 59) == pytest.approx(1.0)
    c[59] = 0
    assert range_pos(h, l, c, 59) == pytest.approx(0.0)
    assert range_pos(h, l, c, 10) is None and range_pos(h, l, c, None) is None

def test_weekly_rsi():
    up = list(range(100)); down = list(range(100, 0, -1))
    assert weekly_rsi(up, 99) == 100.0
    assert weekly_rsi(down, 99) == pytest.approx(0.0)
    assert weekly_rsi(up, 10) is None
