"""Lab run 204: stand-in flags and size maths for the out-of-period tilt test (no downloaded data needed)."""
import lab_tiltoos as t
import mr


def bars(n=25, vol=100.0):
    return [{"t": f"2000-01-{i + 1:02d}", "h": 11.0, "l": 9.0, "c": 10.0, "v": vol} for i in range(n)]


def test_index_flags_match_the_live_tilt_definitions():
    b = bars()
    b[-1].update(c=9.2, v=200.0)                      # close near the low, double volume
    F = t.index_flags(b)
    assert F[b[-1]["t"]] == (True, True) and F[b[10]["t"]] == (False, False)
    m, _ = mr.tilt_multiplier({}, b)                  # live: dispersion off (no data), IBS on, volume on
    assert m == round(t.mult([False, True, True]), 3)


def test_multiplier_is_clipped_like_live():
    assert t.mult([True, True, True]) == 1.5 and t.mult([False, False, False]) == 0.5


def test_dispersion_percentile_uses_earlier_days_only():
    dates = [f"d{i:04d}" for i in range(80)]
    a = [100.0 + (i % 2) for i in range(80)]
    b = [100.0 - (i % 2) for i in range(80)]
    full = t.disp_flags([(dates, a), (dates, b)], 2)
    cut = t.disp_flags([(dates[:70], a[:70]), (dates[:70], b[:70])], 2)
    assert all(full[d] == v for d, v in cut.items())
    assert full["d0030"] is False                     # fewer than 60 earlier days


def test_weighted_average_and_pf():
    T = [{"t": "a", "pnl_pct": 2.0}, {"t": "b", "pnl_pct": -1.0}]
    avg, pf = t.weighted(T, {"a": 1.5, "b": 0.5})
    assert abs(avg - 1.25) < 1e-9 and abs(pf - 6.0) < 1e-9
