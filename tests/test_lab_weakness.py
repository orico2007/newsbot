import lab_weakness as W
import lab_weakness2 as V
import lab_weakness3 as C

def bars(o, h, l, c):
    n = len(c)
    return {"t": [f"2021-01-{i+1:02}" for i in range(n)], "o": o, "h": h, "l": l, "c": c, "atr": [1.0] * n}

def test_limit_fills_at_the_open_on_a_gap_else_at_the_limit():
    A = bars([95, 101], [96, 102], [94, 99], [95, 101])
    assert W.limit_fill(A, 0, 100) == 95 and W.limit_fill(A, 1, 100) == 100
    assert W.limit_fill(A, 1, 98) is None and W.limit_fill(A, 1, 99, through=0.001) is None

def test_exit_limit_moves_with_the_last_close_and_open_trades_are_kept():
    A = bars([100, 90, 92], [100, 101, 93], [100, 88, 91], [100, 90, 92])
    px, j, closed = W.exit_target(A, 0, 100, 0.0175)          # bar 1 limit 101.75 missed; bar 2 limit 91.575, gap open 92
    assert (px, j, closed) == (92, 2, True)
    B = bars([100, 90], [100, 91], [100, 80], [100, 85])
    assert W.exit_target(B, 0, 100, 0.0175) == (85, 1, False)  # never filled: marked at the last close, not dropped
    assert W.exit_target(B, 0, 100, 0.0175, stop=82) == (82, 1, True)

def test_orders_are_chosen_before_fills_are_known():
    fills = bars([10, 9, 9], [10, 9, 9.5], [10, 8, 9], [10, 9, 9.5])
    misses = bars([10, 11, 11], [10, 12, 12], [10, 10.5, 11], [10, 11, 11])
    AS = {"AAA": misses, "BBB": fills}
    by = {"2021-01-01": [("AAA", 0), ("BBB", 0)]}
    T, placed = V.live_orders(AS, by, orders=1)
    assert T == [] and placed == 1                             # the best-ranked order missed; no switching to the one that filled
    T, placed = V.live_orders(AS, by, orders=2)
    assert [t["sym"] for t in T] == ["BBB"] and placed == 2

def test_close_only_exit():
    assert C.exit_close([100, 90, 91, 93], 1) == (3, True)
    assert C.exit_close([100, 90, 89], 1) == (2, False)
