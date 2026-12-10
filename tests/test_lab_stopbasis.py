import lab_stopbasis as S

def bars(rows):
    """rows of (open, high, low, close); entry bar first, ATR 1."""
    o, h, l, c = map(list, zip(*rows))
    return {"o": o, "h": h, "l": l, "c": c, "atr": [1.0] * len(c), "t": [f"2025-01-{i + 1:02d}" for i in range(len(c))]}

DIP = bars([(100, 101, 99, 100), (99, 99, 95, 98), (98, 98.5, 97, 97.5), (98, 103, 98, 102)])

def test_resting_stop_hits_on_the_intraday_low():
    r = S.exit_trade(DIP, 0)
    assert r["why"] == "rest" and r["held"] == 1 and r["pnl_pct"] < -4

def test_close_only_stop_ignores_the_intraday_low():
    r = S.exit_trade(DIP, 0, rest_k=None, close_k=4.0)
    assert r["why"] == "bounce" and r["held"] == 3 and r["pnl_pct"] > 1.5

def test_arm_day_two_skips_the_first_bar():
    assert S.exit_trade(DIP, 0, arm=2)["why"] == "bounce"

def test_close_stop_fill_at_close_or_next_open():
    A = bars([(100, 101, 99, 100), (99, 99, 94, 95), (93, 94, 92, 93)])
    a = S.exit_trade(A, 0, rest_k=None, close_k=4.0)
    b = S.exit_trade(A, 0, rest_k=None, close_k=4.0, next_open=True)
    assert a["why"] == b["why"] == "close" and a["held"] == 1 and b["held"] == 2 and b["pnl_pct"] < a["pnl_pct"]
