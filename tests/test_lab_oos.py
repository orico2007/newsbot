"""Lab run 201: the close-only proxy used for the 1991-2019 out-of-period test (no downloaded data needed)."""
import lab_oos as o


def series(c):
    return o.build([f"2000-{i:05d}" for i in range(len(c))], c, 1.8)


def test_atr_proxy_is_scaled_wilder_mean_of_close_changes():
    c = [100 + (i % 2) for i in range(30)]          # every change is exactly 1
    a = o.atr_proxy(c, 2.0)
    assert a[13] is None and a[14] == 2.0 and abs(a[-1] - 2.0) < 1e-9


def test_trigger_needs_uptrend_and_oversold():
    up = [100 + i * 0.5 for i in range(260)]
    assert o.trigger(series(up), 259) is None       # no pullback
    dip = up[:-3] + [up[-4] - 1.5, up[-4] - 3, up[-4] - 4.5]
    assert o.trigger(series(dip), 259) in ("E", "F")
    down = [300 - i * 0.5 for i in range(260)]
    assert o.trigger(series(down), 259) is None


def test_sim_exits_on_proxy_then_on_time_stop():
    base = [100 + (i % 2) * 0.1 for i in range(40)]
    A = series(base[:30] + [99, 98.9, 99.5, 99.6, 99.7])
    r = o.sim(A, 30, "max2")
    assert r["te"] == A["t"][32] and r["pnl_pct"] > 0
    B = series(base[:30] + [99 - i * 0.001 for i in range(12)])   # never closes above the prior two closes
    s = o.sim(B, 30, "max2")
    assert s["te"] == B["t"][30 + o.HOLD]


def test_sim_stop_is_checked_on_the_close():
    base = [100 + (i % 2) * 0.1 for i in range(30)]
    A = series(base + [99, 90, 120])
    r = o.sim(A, 30, "max2")
    assert r["te"] == A["t"][31] and r["pnl_pct"] < -8


def test_keep_applies_only_the_filters_that_are_on():
    s = dict(gate=False, breadth=0.05, vol=1.0, z=-1.0)
    off = dict(gate=False, breadth=None, vol=None, z=None)
    assert o.keep(s, off)
    for k, v in (("gate", True), ("breadth", 0.1), ("vol", 1.75), ("z", -1.5)):
        assert not o.keep(s, dict(off, **{k: v}))
