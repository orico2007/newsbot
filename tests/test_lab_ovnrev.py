import lab_ovnrev as L

def _days():
    base = dict(sd=0.02, up=True, mup=True, dv=1.0, open_low=False, open_high=False)
    return {"2022-03-01": [dict(base, sym="AAPL", gap=-0.05, oc=1.0), dict(base, sym="MSFT", gap=0.0, oc=0.0),
                           dict(base, sym="NVDA", gap=0.05, oc=-1.0)]}, {"2022-03-01": (0.0, 0.5)}

def test_long_buys_only_the_gap_down_stock_and_pays_slippage():
    d, s = _days()
    T = L.trades(d, s)
    assert [t["sym"] for t in T] == ["AAPL"] and T[0]["t_exit"] == T[0]["t"]
    assert 0.89 < T[0]["pnl_pct"] < 0.91

def test_short_and_hedge_and_sealed_year():
    d, s = _days()
    S = L.trades(d, s, side="short")
    assert [t["sym"] for t in S] == ["NVDA"] and 0.89 < S[0]["pnl_pct"] < 0.91
    assert L.trades(d, s, hedge=True)[0]["pnl_pct"] < L.trades(d, s)[0]["pnl_pct"] - 0.5
    assert L.trades({"2026-03-02": d["2022-03-01"]}, {"2026-03-02": (0.0, 0.0)}) == []
