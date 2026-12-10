from lab_washage import washout_state

def test_age_load_quiet():
    f = [False, True, True, False, False, True]
    assert washout_state(f, window=3) == [(0, 0, None), (1, 0, None), (2, 1, None), (0, 2, None), (0, 2, None), (1, 1, 2)]

def test_state_uses_no_future_days():
    f = [True, False, True, True, False, True]
    full = washout_state(f)
    for k in range(1, len(f) + 1):
        assert washout_state(f[:k]) == full[:k]
