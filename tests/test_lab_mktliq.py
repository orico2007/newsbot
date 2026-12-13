import lab_mktliq as L

def test_spread_is_zero_at_mid_range_closes_and_ignores_later_days():
    h, l, c = [11.0] * 40, [9.0] * 40, [(11.0 * 9.0) ** 0.5] * 40
    assert L.chl_spread(h, l, c, 30) < 1e-9
    top = [11.0] * 40
    a = L.chl_spread(h, l, top, 30)
    assert a > 0.1
    h2, c2 = h[:31] + [99.0] * 9, top[:31] + [99.0] * 9
    assert L.chl_spread(h2, l, c2, 30) == a

def test_spread_and_amihud_return_none_on_bad_bars():
    h, l, c = [11.0] * 40, [9.0] * 40, [10.0] * 40
    l[25] = 0
    assert L.chl_spread(h, l, c, 30) is None and L.chl_spread(h, l, c, 10) is None
    assert L.amihud([10.0, 11.0], [1, 0], 1) is None
    assert abs(L.amihud([10.0, 11.0], [1, 100], 1) - 0.1 / 1100) < 1e-12

def test_relative_compares_with_trailing_median_only():
    days = [f"d{i:04}" for i in range(200)]
    s = {d: 1.0 for d in days}
    s[days[150]] = 3.0
    r = L.relative(s, days)
    assert days[L.MIN_HIST - 2] not in r and r[days[149]] == 1.0 and r[days[150]] == 3.0 and r[days[151]] == 1.0
