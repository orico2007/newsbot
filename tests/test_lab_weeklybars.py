import datetime
import lab_weeklybars as L

def daily(weeks=45):
    d0 = datetime.date(2024, 1, 1)                     # a Monday
    t = [(d0 + datetime.timedelta(weeks=w, days=k)).isoformat() for w in range(weeks) for k in range(5)]
    n = len(t)
    return {"t": t, "o": [100.0] * n, "h": [101.0] * n, "l": [99.0] * n, "c": [100.0] * n, "v": [1] * n}

def test_weekly_bars():
    A = daily(); A["h"][2] = 110; A["c"][4] = 105
    W = L.weekly(A)
    assert len(W["c"]) == 45 and W["h"][0] == 110 and W["c"][0] == 105 and W["last"][1] == 9

def test_trade_exits():
    A = daily(); W = L.weekly(A); w = 20
    r = L.trade(A, W, w)
    assert r["held"] == 30                             # never closes above the prior high: 6 weeks
    A = daily(); A["c"][W["last"][w + 2]] = 102
    assert L.trade(A, L.weekly(A), w)["held"] == 10    # weekly close above the prior week's high
    A = daily(); A["l"][W["last"][w] + 3] = 50
    r = L.trade(A, L.weekly(A), w)
    assert r["held"] == 3 and r["pnl_pct"] < -3        # daily stop inside the week

def test_unfinished_week_does_not_exit():
    A = daily(22)
    for k in A: A[k] = A[k][:-2]                       # last week ends on a Wednesday
    A["c"][-1] = 102
    assert L.trade(A, L.weekly(A), 20) is None
