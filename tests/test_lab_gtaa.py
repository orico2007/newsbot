import lab_gtaa as g

def _days(): return [f"2024-{m:02}-{d:02}" for m in range(1, 5) for d in range(1, 22)]

def test_rebalance_days_are_month_ends_and_last_day_is_not_one():
    assert g.rebalance_days(_days()) == [20, 41, 62]
    assert g.rebalance_days(_days(), offset=4) == [24, 45, 66]

def test_month_closes_never_look_ahead_and_ignore_the_recent_month_end():
    days = _days(); P = {"X": list(range(len(days)))}
    for off in (0, 4, 16):
        assert g.month_closes(days, P, "X", 41 + off) == [20, 41 + off]

def test_weights_apply_from_the_next_day_and_turnover_is_charged():
    days = _days(); P = {"X": [100 * 1.01 ** i for i in range(len(days))]}
    r, turn, _ = g.run(days, P, lambda m: {"X": 1.0}, start=days[0])
    assert abs(r[days[20]] + 0.0005) < 1e-12 and abs(r[days[21]] - 0.01) < 1e-12
    assert abs(turn - 1.0) < 1e-9

def test_combine_uses_only_free_cash():
    out = g.combine({"d": 0.0}, {"d": 0.8}, {"d": 0.10}, 0.6)
    assert abs(out["d"] - 0.02) < 1e-12
