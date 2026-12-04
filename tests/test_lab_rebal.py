import lab_rebal as R

def test_threshold_signal_is_causal_and_resets_outside_the_band():
    rs = [0.10, 0.0, -0.02, 0.01]; rb = [0.0, 0.0, 0.0, 0.0]
    full = R.threshold_signal(rs, rb)
    assert R.threshold_signal(rs[:2], rb[:2]) == full[:2]          # no later data used
    one = R.threshold_signal(rs, rb, bands=[0.0])
    assert one[0] > 0 and abs(one[1]) < 1e-12 and one[2] < 0       # band 0 resets after every drift

def test_calendar_position_month_end_and_reversal():
    days = [f"2024-01-{d:02d}" for d in range(2, 12)] + [f"2024-02-{d:02d}" for d in range(1, 4)]
    cal = R.calendar_signal(days, [0.01] * len(days), [0.0] * len(days))
    assert cal[10] < cal[9]                                          # reset at the month-end close
    pos = R.calendar_position(days, cal)
    assert pos[3] == 0 and pos[4:9] == [-1] * 5                      # stocks overweight: short into the last 5 sessions
    assert pos[9] == 1                                               # reversal on the first session of the next month
    assert pos[11] == 0                                              # unfinished month: no month-end trade
