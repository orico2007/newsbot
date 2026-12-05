import lab_lefttail as L

def test_percentile_and_var1():
    assert L.percentile([3, 1, 2], 0.5) == 2
    assert abs(L.percentile([0, 10], 0.1) - 1.0) < 1e-12
    c = [100.0] * 200
    c[150:] = [90.0] * 50                       # one -10% day
    assert L.var1(c, 119) is None
    assert L.var1(c, 140) == 0                  # the drop is in the future: no look-ahead
    assert L.var1(c, 199) >= 0

def test_recent_flags_use_only_the_older_threshold():
    c = [100.0 + (k % 2) for k in range(250)]
    c[240:] = [x * 0.8 for x in c[240:]]        # crash inside the last 21 sessions
    assert L.recent_flags(c, 249) == (True, False)
    assert L.recent_flags(c, 239) == (False, False)
    assert L.recent_flags(c, 150) is None

def test_rank_frac():
    assert L.rank_frac(3, [1, 2, 3, 4]) == 0.5
