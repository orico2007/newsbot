import lab_ath as L

def test_is_ath_needs_history_and_a_new_high():
    assert L.is_ath([1, 2, 1, 3, 2, 3], min_hist=2) == [False, False, False, True, False, True]

def test_trailing_stop_never_moves_down():
    c, a = [100, 110, 120, 111, 109, 130], [5, 5, 5, 50, 5, 5]
    assert L.exit_of(c, a, 0, 2) == (4, True)          # peak 120, stop stays 110 though ATR jumped

def test_position_still_open_at_the_end():
    assert L.exit_of([100, 101, 102], [5, 5, 5], 0, 10) == (2, False)

def test_blend_adds_scaled_daily_returns():
    out = L.blend([100, 110], [100, 120], 0.5)
    assert abs(out[-1] - 120.0) < 1e-9
