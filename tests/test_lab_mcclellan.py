import pytest
from lab_mcclellan import ad_series, mcclellan, tilt

def test_ad_series_and_oscillator():
    days = [f"2024-01-{d:02d}" for d in range(1, 5)]
    AS = {f"S{k}": {"t": days, "c": [10, 11, 12, 11] if k < 30 else [10, 9, 8, 9]} for k in range(40)}
    r = ad_series(AS)
    assert r["2024-01-02"] == pytest.approx((30 - 10) / 40 * 1000)
    assert r["2024-01-04"] == pytest.approx((10 - 30) / 40 * 1000)
    M = mcclellan(r)
    assert M["2024-01-02"][0] == 0  # both EMAs seeded at the first value
    o3 = M["2024-01-03"][0]; assert o3 == 0  # same value repeated
    assert M["2024-01-04"][0] < 0 and M["2024-01-04"][1] == pytest.approx(M["2024-01-04"][0])

def test_tilt_clips():
    flat = [{"pnl_pct": 2.0}, {"pnl_pct": 1.0}]; tl = [{"pnl_pct": 3.0}, {"pnl_pct": 0.5}]
    out = tilt(flat, tl, lambda t: 1.25)
    assert out[0]["pnl_pct"] == pytest.approx(3.0) and out[1]["pnl_pct"] == pytest.approx(0.625)
