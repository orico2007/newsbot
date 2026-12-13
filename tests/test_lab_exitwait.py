import lab_exitwait as W

def bars(closes, highs=None, lows=None):
    n = len(closes)
    highs = highs or [c + 1 for c in closes]; lows = lows or [c - 1 for c in closes]
    return {"t": [f"2024-01-{i + 1:02d}" for i in range(n)], "c": closes, "o": list(closes), "h": highs, "l": lows, "atr": [2.0] * n}

# signal on bar 0; bar 1 closes above bar 0's high (the live exit), later bars keep rising
UP = [100, 103, 104, 107, 108, 109, 110, 111, 112, 113]

def test_live_exit_takes_first_signal():
    r = W.sim(bars(UP), 0)
    assert r["jx"] == 1 and not r["deferred"]

def test_minimum_hold_ignores_early_signals():
    assert W.sim(bars(UP), 0, min_hold=2)["jx"] == 3      # bar 2 (104) does not clear bar 1's high (104)
    assert W.sim(bars(UP), 0, min_hold=4)["jx"] > 3

def test_wait_sells_at_the_next_close_only_once():
    r = W.sim(bars(UP), 0, defer=lambda A, j: True)
    assert r["jx"] == 2 and r["deferred"]
    assert r["pnl_pct"] > 3

def test_stop_is_checked_before_the_waiting_exit():
    c = [100, 103, 80, 80, 80]
    r = W.sim(bars(c), 0, defer=lambda A, j: True)
    assert r["jx"] == 2 and r["pnl_pct"] < -15           # gap through the stop fills at the open

def test_time_limit_is_never_extended():
    c = [100] * 7 + [103, 104, 105]
    r = W.sim(bars(c), 0, defer=lambda A, j: True)
    assert r["jx"] == 7 and not r["deferred"]

def test_two_day_high_is_stricter():
    a = bars([100, 100, 102, 100, 100], [110, 101, 103, 101, 101])
    assert W.sim(a, 1)["jx"] == 2 and W.sim(a, 1, look=2)["jx"] != 2

def test_close_only_proxy_min_hold_and_wait():
    A = {"t": [f"d{i}" for i in range(10)], "c": [100, 100, 103, 104, 105, 106, 107, 108, 109, 110], "atr": [2.0] * 10, "s5": [99.0] * 10}
    assert W.sim_close(A, 1, "sma5")["te"] == "d2"
    assert W.sim_close(A, 1, "sma5", min_hold=2)["te"] == "d3"
    assert W.sim_close(A, 1, "sma5", wait=lambda A, j: True)["te"] == "d3"

def test_ibs():
    assert W.ibs({"h": [10], "l": [0], "c": [8]}, 0) == 0.8
    assert W.ibs({"h": [5], "l": [5], "c": [5]}, 0) == 0.5
