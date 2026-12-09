import lab_dipthermo as D

CAL = [f"2024-01-{i:02d}" for i in range(1, 31)]

def test_only_exits_strictly_before_the_signal_day_count():
    closed = [("2024-01-05", 100.0), ("2024-01-10", 1.0), ("2024-01-12", 3.0), ("2024-01-20", 50.0)]
    # window of 10 sessions before 01-20 is 01-10..01-19; the same-day exit and the older one are excluded
    assert D.thermo(closed, CAL, "2024-01-20", 10, min_n=2) == 2.0

def test_none_without_enough_history_or_trades():
    assert D.thermo([("2024-01-02", 1.0)], CAL, "2024-01-05", 10, min_n=1) is None
    assert D.thermo([("2024-01-12", 1.0)], CAL, "2024-01-20", 10, min_n=2) is None

def test_clip_tilt():
    assert D.clip_tilt(3.0, 2.0, None) == 3.0
    assert D.clip_tilt(3.0, 2.0, True) == 3.0      # already at the 1.5x cap
    assert D.clip_tilt(1.0, 2.0, False) == 1.0     # already at the 0.5x floor
    assert D.clip_tilt(2.0, 2.0, True) == 2.5
