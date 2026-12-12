"""Lab run 203: the own-history measures use only closes before the month they are applied to (no data needed)."""
import lab_ownslope as s


def test_pairs_stay_inside_the_window():
    x = [None] * 7 + [float(i) for i in range(8, 60)]      # history starts at index 7
    P = s.pairs(x, 7, 59 - 1, 5)
    assert P and P[0] == (x[15] / x[10] - 1, x[20] / x[15] - 1)     # first block end with a full past block is 15


def test_slope_sign():
    assert s.slope([(i, -0.5 * i) for i in range(40)]) == -0.5
    assert s.slope([(1, 1)] * 10) is None


def test_table_has_no_lookahead():
    days = [f"{2000 + m // 12}-{m % 12 + 1:02d}-{d:02d}" for m in range(40) for d in range(1, 21)]
    c = [100 + (i * 7919 % 13) for i in range(len(days))]
    index = {d: 1.0 for d in days}
    a = s.table({"X": {"t": days, "c": c}}, index, look=400, min_n=100)
    mo = sorted(a["w"])[5]
    first = next(i for i, d in enumerate(days) if d[:7] == mo)
    changed = c[:first] + [v * (2 + i % 3) for i, v in enumerate(c[first:])]
    b = s.table({"X": {"t": days, "c": changed}}, index, look=400, min_n=100)
    for k in s.MEASURES + s.CONTROLS:
        assert a[k].get(mo, {}) == b[k].get(mo, {})


def test_good_half_direction():
    tab = {"w": {"2001-01": {"A": -0.2, "B": 0.2}}, "dip": {"2001-01": {"A": 0.0, "B": 0.01}}}
    assert s.good(tab, "w", "2001-01", "A") and not s.good(tab, "w", "2001-01", "B")
    assert s.good(tab, "dip", "2001-01", "B") and s.good(tab, "dip", "2001-01", "Z") is None
