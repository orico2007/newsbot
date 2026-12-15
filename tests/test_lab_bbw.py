import lab_bbw as B

def test_bw_constant_series_is_zero_and_nonpositive_mean_is_none():
    assert B.bw([5.0] * 30, 29) == 0.0
    assert B.bw([0.0] * 30, 29) is None

def test_bwp_needs_history_and_excludes_signal_bar():
    assert B.bwp([1.0] * 50, 49) is None
    assert B.bwp([1.0] * 200, None) is None
    calm = [100.0 + (i % 2) for i in range(300)]
    spike = calm[:250] + [150.0] + calm[251:]
    # bar 250 is the signal bar: a spike there must not change the feature computed from bars < 250
    assert B.bwp(calm, 250) == B.bwp(spike, 250)

def test_bwp_high_when_bands_are_wider_than_history():
    c = [100.0 + (i % 2) * 0.1 for i in range(200)] + [100 + 5 * (i % 2) for i in range(30)]
    assert B.bwp(c, 230) == 1.0
