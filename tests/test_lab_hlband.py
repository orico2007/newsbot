import pytest
pytest.importorskip("numpy")   # lab-only dependency; CI does not install numpy
import lab_hlband as m


def flat(n=40):
    return {"t": [f"d{i:03}" for i in range(n)], "o": [100.0] * n, "h": [101.0] * n, "l": [99.0] * n, "c": [100.0] * n, "atr": [2.0] * n}


def test_band_signal_needs_deep_close_and_low_ibs():
    A = flat(); i = 30
    assert not m.band_signal(A, i)
    A["h"][i], A["l"][i], A["c"][i] = 96.0, 94.0, 94.2      # band = 101 - 2.5 * 2 = 96
    assert m.band_signal(A, i)
    A["c"][i] = 95.8                                         # still under the band, but closes near the high
    assert not m.band_signal(A, i)


def test_sim_band_exits_on_close_above_prior_high_and_honours_stop():
    A = flat(); i = 10
    A["c"][12] = 102.0; A["h"][12] = 102.0
    r = m.sim_band(A, i)
    assert r["held"] == 2 and r["pnl_pct"] > 1.5
    A["l"][11] = 80.0
    s = m.sim_band(A, i, stop_k=4.0)
    assert s["held"] == 1 and s["pnl_pct"] < -7.9
    assert m.sim_band(A, i)["held"] == 2                     # no stop in the published base rules
