import lab_earnrule as L

T = ["2024-01-%02d" % d for d in (2, 3, 4, 5, 8, 9, 10)]

def test_real_reaction_session_depends_on_timing():
    assert L.real_reactions(T, "bmo", "24-01-04") == [2]
    assert L.real_reactions(T, "amc", "24-01-04") == [3]
    assert L.calendar_day(3, "amc") == 2 and L.calendar_day(2, "bmo") == 2

def test_blackout_window_is_zero_to_two_sessions():
    assert [L.blocked(i, [10]) for i in (7, 8, 9, 10, 11)] == [False, True, True, True, False]

def test_hold_is_capped_to_the_day_before_the_report():
    assert L.capped_hold(5, [10]) == 4
    assert L.capped_hold(5, [40]) == L.HOLD
    assert L.capped_hold(5, [2]) == L.HOLD
    assert L.capped_hold(5, [6]) == 1

def test_quarterly_peaks_one_per_block():
    dates = ["2024-%02d-15" % m for m in range(1, 13)]
    scores = [9, 1, 1, 8, 1, 1, 7, 1, 1, 6, 1, 1]
    peaks = L.quarterly_peaks(dates, scores)
    assert {0, 3, 6, 9} <= set(peaks) and len(peaks) <= 5

def test_gap_score_zero_without_history_variation():
    c = [100.0] * 70
    assert L.gap_score(c, c, [1] * 70, 65, 0.0) == 0.0
