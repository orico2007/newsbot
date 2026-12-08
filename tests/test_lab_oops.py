import lab_oops as L


def test_signal_requires_gap_below_prior_low_and_recovery():
    o = [10.0, 9.0]; h = [10.2, 9.6]; l = [9.5, 8.8]; c = [9.6, 9.4]   # bar0 bearish, bar1 opens 9.0 < 9.5 low, high 9.6 >= 9.5
    assert L.signal(o, h, l, c, 1)
    assert not L.signal(o, [10.2, 9.4], l, c, 1)                     # never trades back to the prior low
    assert not L.signal([10.0, 9.6], h, l, c, 1)                      # no gap below the prior low
    assert not L.signal([9.0, 9.0], h, l, [9.6, 9.4], 1)              # prior bar bullish
    assert L.signal([9.0, 9.0], h, l, [9.6, 9.4], 1, bear=False)
    assert not L.signal(o, h, l, c, 1, min_gap_atr=0.5, atr=2.0)      # gap 0.5 < 0.5 x 2.0
    assert L.signal(o, h, l, c, 1, min_gap_atr=0.5, atr=1.0)


def test_exit_first_profitable_open_else_cap_close():
    o = [10, 9, 9.4, 9.7, 9.3]; h = [10, 9.6, 9.8, 9.9, 9.5]; c = [9.6, 9.4, 9.5, 9.6, 9.2]
    assert L.exit_at(o, h, c, 1, 9.5, "open", cap=5) == (3, 9.7)
    assert L.exit_at(o, h, c, 1, 9.8, "open", cap=2) == (3, 9.6)     # never a profitable open: close of i+cap
    assert L.exit_at(o, h, c, 1, 9.5, "close0") == (1, 9.4)
