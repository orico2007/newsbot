from lab_gateage import ratios, gate_state


def test_ratios_warmup_and_value():
    assert ratios([1, 1, 4], n=3) == [None, None, 2.0]


def test_plain_cross_counts_age_from_one_and_resets():
    assert gate_state([None, 1.1, 1.2, 1.0, 1.3]) == [(False, 0), (True, 1), (True, 2), (False, 0), (True, 1)]


def test_band_needs_entry_level_and_holds_until_exit_level():
    got = gate_state([1.005, 1.02, 0.995, 0.98, 1.005], on=1.01, off=0.99)
    assert [on for on, _ in got] == [False, True, True, False, False]
    assert got[2] == (True, 2)
