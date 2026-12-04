import lab_annprem26 as M

def test_truncated_trades_are_dropped_but_stopped_ones_kept():
    A = {"c": [1.0] * 30}                      # last index 29
    assert M.complete(A, 19, {"held": 10})     # full window available
    assert not M.complete(A, 25, {"held": 4})  # time exit forced by the end of data
    assert M.complete(A, 25, {"held": 2})      # stopped out before the data ran out

def test_verdict_needs_both_conditions():
    assert M.verdict(90, 1.31)
    assert not M.verdict(89.9, 2.0)
    assert not M.verdict(99, 1.3)
