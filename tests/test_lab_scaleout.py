import lab_scaleout as S

def bars(closes, highs=None, lows=None):
    n = len(closes)
    return dict(c=closes, o=closes, h=highs or [x + 1 for x in closes], l=lows or [x - 1 for x in closes],
                s5=[None] * n, r2=[None] * n, atr=[1.0] * n)

def test_second_leg_next_trigger_and_time_limit():
    A = bars([100, 103, 103, 106, 107])
    assert S.second_leg(A, 1, 4, 90, "next") == (106, 3)
    assert S.second_leg(bars([100, 103, 103, 103]), 1, 9, 90, "next") == (103, 3)

def test_second_leg_stop_and_nothing_left():
    A = bars([100, 103, 95], lows=[99, 102, 89])
    assert S.second_leg(A, 1, 4, 90, "next") == (90, 2)
    assert S.second_leg(A, 2, 4, 90, "next") == (None, 2)

def test_triggered_only_on_prior_high_close():
    assert S.triggered(bars([100, 103]), 1, 90)
    assert not S.triggered(bars([100, 100]), 1, 90)
    assert not S.triggered(bars([100, 103], lows=[99, 89]), 1, 90)

def test_blend_keeps_first_exit_when_not_triggered():
    A = bars([100, 100, 100])
    assert S.blend(A, 0, 1, -1.0, "next") == (-1.0, 1, None)
