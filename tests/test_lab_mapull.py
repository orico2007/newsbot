import lab_mapull as M


def test_flags_down_days_use_past_closes_only():
    c = [100 + i for i in range(210)] + [308, 307, 306, 320]
    f = M.flags(c, "3")
    assert f[212] and not f[211] and not f[213]
    assert M.flags(c[:213], "3") == f[:213]


def test_trades_and_daily_charge_costs_and_do_not_overlap():
    d = ["2022-01-%02d" % k for k in range(3, 8)]
    P = {"A": (d, [100.0, 100.0, 101.0, 101.0, 101.0])}
    sig = {"A": {d[1]}}
    T = M.trades(P, sig, slip=0.0)
    assert len(T) == 1 and abs(T[0]["pnl_pct"] - 1.0) < 1e-9
    assert len(M.trades(P, {"A": {d[1], d[2]}}, hold=2)) == 1
    r = M.daily(P, sig, d, slip=0.05)
    assert abs(r[d[1]] + 0.0005) < 1e-9          # cost of buying at the signal close
    assert abs(r[d[2]] - (0.01 - 0.0005)) < 1e-4  # next day's move less the cost of selling
    assert r[d[3]] == 0 and r[d[4]] == 0
