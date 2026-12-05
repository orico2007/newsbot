import random
import lab_tripwire as T

def test_metrics():
    assert T.win_rate([1, -1, 2, -2]) == 50 and T.profit_factor([3, -1]) == 3 and T.profit_factor([1]) == float("inf")

def test_sample_keeps_days_whole_and_cuts_to_size():
    days = T.by_day([{"t": "2025-01-02", "pnl_pct": 1}, {"t": "2025-01-02", "pnl_pct": 2}, {"t": "2025-01-03", "pnl_pct": -1}])
    assert days == [[1, 2], [-1]]
    assert len(T.sample(days, 7, random.Random(0))) == 7

def test_tripwire_catches_a_clearly_worse_setup():
    r = T.tripwire([[1.0], [1.0], [1.0], [-1.0]], [[-1.0]], 20, k=300)
    assert r["win"]["caught"] == 1.0 and r["win"]["line"] < 75
