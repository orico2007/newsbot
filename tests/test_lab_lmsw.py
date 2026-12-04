import numpy as np
import lab_lmsw as L


def series(n=700, c2=-0.5, seed=3):
    rng = np.random.default_rng(seed)
    vol = np.exp(10 + rng.normal(0, 0.5, n))
    V = L.vdetrend(vol)
    r = rng.normal(0, 0.01, n)
    for t in range(201, n - 1):
        r[t + 1] += c2 * r[t] * V[t]
    return list(100 * np.cumprod(1 + r)), list(vol)


def test_vdetrend_uses_prior_days_only():
    v = [100.0] * 200 + [100.0 * np.e]
    out = L.vdetrend(v)
    assert out[199] is None and abs(out[200] - 1.0) < 1e-9


def test_c2_recovers_sign_and_has_no_lookahead():
    c, v = series()
    out, _, _ = L.c2_series(c, v)
    assert out[449] is None and out[-1][1] < -0.3
    cut = 600
    short, _, _ = L.c2_series(c[:cut + 1], v[:cut + 1])
    assert short[cut] == out[cut]
