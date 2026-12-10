from lab_recency import high_stats

def test_high_stats_uses_latest_high_and_window_only():
    c = [99, 5, 10, 8, 10, 9]
    assert high_stats(c, 5, n=5) == (1, 0.9)  # tie at 10: the later one counts; 99 is outside the window
    assert high_stats(c, 4, n=3) == (0, 1.0)

def test_high_stats_needs_full_window():
    assert high_stats([1, 2, 3], 1, n=3) is None
