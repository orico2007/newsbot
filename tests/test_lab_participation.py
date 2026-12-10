import lab_participation as P

def test_share_above_own_sma_ignores_stocks_without_it():
    AS = {"a": {"t": ["d1", "d2"], "c": [10, 12], "s50": [11, 11]},
          "b": {"t": ["d1", "d2"], "c": [10, 9], "s50": [None, 10]},
          "c": {"t": ["d1", "d2"], "c": [5, 6], "s50": [4, 4]}}
    assert P.participation(AS, 50, min_stocks=2) == {"d1": 0.5, "d2": 2 / 3}

def test_days_with_too_few_stocks_are_left_out():
    AS = {"a": {"t": ["d1"], "c": [10], "s200": [9]}}
    assert P.participation(AS, 200, min_stocks=2) == {}
