import pytest
from lab_retrace import shape, tilt

def _bars(n=80):
    # flat base at 10, rally to 20 at bar 70, pullback to 17 at bar 79
    c = [10.0] * 60 + [10.0 + i for i in range(1, 11)] + [19.5, 19, 18.5, 18, 17.8, 17.6, 17.4, 17.2, 17.1, 17.0]
    return {"h": [x + 0.0 for x in c], "l": [x for x in c], "c": c}

def test_shape_retrace_age_broke():
    A = _bars(); i = len(A["c"]) - 1
    rt, age, broke = shape(A, i)
    assert rt == pytest.approx((20 - 17) / (20 - 10)) and age == i - 69 and broke is False
    assert shape(A, 50) is None

def test_tilt_clips_with_live_tilt():
    f = [dict(pnl_pct=2.0), dict(pnl_pct=2.0)]; t = [dict(pnl_pct=3.0, x=1), dict(pnl_pct=1.0, x=0)]
    out = tilt(f, t, lambda u: u["x"] == 1)
    assert out[0]["pnl_pct"] == pytest.approx(3.0) and out[1]["pnl_pct"] == pytest.approx(2.0 * 0.5)
