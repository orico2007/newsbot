import pytest
np = pytest.importorskip("numpy")
import lab_fragility as F

def test_absorption_and_corr_extremes():
    rng = np.random.default_rng(1); f = rng.normal(size=(500, 1))
    same = np.hstack([f, f, f, f]) + rng.normal(scale=1e-3, size=(500, 4)); indep = rng.normal(size=(500, 4))
    assert F.absorption(same, 1) > .99 and F.absorption(indep, 1) < .4
    assert F.avg_corr(same) > .99 and abs(F.avg_corr(indep)) < .1

def test_turbulence_flags_unusual_day():
    H = np.random.default_rng(2).normal(size=(300, 3))
    assert F.turbulence(H, np.array([5., -5., 5.])) > 10 * F.turbulence(H, H.mean(axis=0) + .1)

def test_trailing_measures_use_no_future():
    s = {f"d{i:04}": float(i % 17) for i in range(400)}; cut = {k: v for k, v in s.items() if k <= "d0300"}
    for fn in (F.trail_rank, F.std_shift):
        full, part = fn(s), fn(cut)
        assert part and all(full[k] == v for k, v in part.items())

def test_shifted_keeps_share_and_rescale_keeps_average_size():
    f = {f"d{i}": i < 3 for i in range(10)}; g = F.shifted(f, 4)
    assert sum(g.values()) == 3 and g != f
    B = [{"t": f"d{i}", "pnl_pct": 2.0} for i in range(10)]; T = F.rescale(F.tilt(B, f, .75, 1.25), B)
    assert sum(t["pnl_pct"] for t in T) == pytest.approx(20.0)

def test_beats_treats_no_loser_pf_as_infinite():
    assert F.beats(2.0, [1.0, None]) == 50 and F.beats(None, [1.0, 3.0]) == 100
