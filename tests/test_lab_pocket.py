import random
import lab_pocket as P, lab_pocket3 as Q

def A_of(n=230):
    c = [50 + i * 0.1 for i in range(n)]; v = [100.0] * n
    A = {"t": [f"d{i:04}" for i in range(n)], "c": c, "o": c[:], "v": v, "l": [x - 2 for x in c], "h": [x + 1 for x in c],
         "atr": [1.0] * n, "s10": [x - 0.5 for x in c], "s50": [x - 2.4 for x in c], "s200": [x - 8 for x in c]}
    i = 220; c[i - 3] = c[i - 4] - 0.5; v[i - 3] = 150.0; v[i] = 300.0
    return A

def test_pivot_needs_volume_above_the_biggest_down_day():
    A = A_of()
    assert P.pivot(A, 220) == 2.0
    A["v"][220] = 150.0
    assert P.pivot(A, 220) is None and P.pivot(A, 220, volume=False) == 1.0

def test_pivot_rejects_extended_and_down_days():
    A = A_of(); A["s10"][220] = A["c"][220] / 1.10
    assert P.pivot(A, 220) is None
    A = A_of(); A["c"][220] = A["c"][219] - 1
    assert P.pivot(A, 220) is None

def test_trade_stops_at_the_pivot_low_and_exits_below_sma10():
    A = A_of(); A["l"][222] = A["l"][220] - 1; A["o"][222] = A["c"][222]
    t = P.trade(A, 220, "s10")
    assert t["te"] == "d0222" and t["pnl_pct"] < 0
    A = A_of(); A["s10"][221] = A["c"][221] + 1
    assert P.trade(A, 220, "s10")["te"] == "d0221"
    assert P.trade(A_of(222), 220, "t20") is None                      # horizon not finished

def test_had_pivot_looks_only_before_the_signal_and_nulls_keep_counts():
    A = A_of()
    assert P.had_pivot(A, 221, 5) and not P.had_pivot(A, 220, 5)
    flat = [{"sym": "X", "t": "d0221", "pnl_pct": 2.0}, {"sym": "X", "t": "d0219", "pnl_pct": 1.0}]
    idx = {"X": {d: i for i, d in enumerate(A["t"])}}
    f = Q.flags_from(flat, idx, {"X": {220}}, 5)
    assert f == [True, False] and Q.gap(flat, f) == 1.0 and Q.gap(flat, [True, True]) is None
    s = Q.shifted({"X": {220, 225}}, {"X": 260}, random.Random(1))
    assert len(s["X"]) == 2 and all(210 <= j < 260 for j in s["X"])
