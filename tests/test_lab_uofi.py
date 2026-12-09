import pytest
from lab_uofi import uo, force2

def test_uo_bounds():
    n = 60; up = list(range(1, n + 1))
    h = list(up); l = [x - 2 for x in up]
    assert 50 < uo(h, l, up, 59) <= 100
    dn = up[::-1]; assert 0 <= uo([x + 2 for x in dn], dn, dn, 59) < 50
    assert uo(h, l, up, 10) is None

def test_force2_sign():
    c = list(range(1, 80)); v = [100] * 79
    assert force2(c, v, 70) > 0
    assert force2(c[::-1], v, 70) < 0
    assert force2(c, v, 5) is None
