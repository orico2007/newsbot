import lab_indtrend as L


def test_bands_use_only_past_and_today():
    c = [100 + (i % 7) - 0.1 * i for i in range(80)]
    up, dn = L.bands(c)
    up2, dn2 = L.bands(c[:60])
    assert up[:60] == up2 and dn[:60] == dn2
    assert up[19] is None and up[20] is not None and dn[39] is None and dn[40] is not None


def test_enters_on_breakout_and_exits_on_the_ratcheting_stop():
    c = [100.0] * 50 + [101 + i for i in range(30)] + [130 - 3 * i for i in range(1, 15)]
    held = L.positions(c)
    assert not any(held[:50]) and held[50] and held[79] and not held[-1]


def test_trade_return_is_net_of_both_sides():
    T = L.trades_of(["a", "b", "c", "d"], [10.0, 11.0, 12.0, 12.0], [False, True, True, False], slip=0.05)
    assert len(T) == 1 and T[0]["t"] == "b" and T[0]["held"] == 2
    assert abs(T[0]["pnl_pct"] - ((12 / 11 - 1) * 100 - 0.1)) < 1e-9


def test_sleeve_respects_the_exposure_cap():
    bars = {s: [dict(t=f"2020-{1 + i // 28:02d}-{1 + i % 28:02d}", c=100 + i + (i % 3)) for i in range(336)] for s in "ABCDEFGH"}
    days = [b["t"] for b in bars["A"]]
    _, _, _, used = L.sleeve(bars, list(bars), days, cap=1.0, timed=False)
    assert 0 < used <= 1.0 + 1e-9
