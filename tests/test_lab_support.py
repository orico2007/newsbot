import lab_support as L

def test_pivots_are_window_extremes():
    x = [5, 4, 3, 2, 1, 2, 3, 4, 5, 6, 7]
    assert L.pivots(x, min, w=3) == [4]
    assert L.pivots(x, max, w=3) == []

def test_levels_use_only_the_past_and_need_a_break():
    A = {"l": [5, 4, 3, 4, 5, 6, 7, 8], "h": [6, 5, 9, 5, 6, 7, 10, 8], "c": [5, 5, 8, 5, 6, 7, 9.5, 8]}
    # pivot at 2, confirmation needs w=2 bars: unknown at bar 4, known at bar 5
    assert L.levels(A, 4, [2], [2], w=2) == ([], [])
    assert L.levels(A, 5, [2], [2], w=2) == ([3], [])          # high 9 not yet broken
    assert L.levels(A, 7, [2], [2], w=2) == ([3], [9])         # close 9.5 at bar 6 broke it
    assert L.levels(A, 7, [2], [2], look=4, w=2) == ([], [])   # too old

def test_touches():
    assert L.touches(10.0, [10.4], 1.0, 0.5)
    assert not L.touches(10.0, [10.6], 1.0, 0.5)
