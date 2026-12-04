import lab_cscv as L

def _path(f):
    return [(f(i), max(f(i), 0.0), max(-f(i), 0.0), 5) for i in range(60)]

def test_a_truly_better_config_gives_zero_pbo():
    good = _path(lambda i: 2.0 + (i % 3)); mid = _path(lambda i: (i % 3) - 0.9); bad = _path(lambda i: (i % 3) - 1.5)
    R = L.cscv([bad, good, mid], "sharpe")
    assert len(R) == 252 and all(x["best"] == 1 and x["rank"] == 1.0 for x in R)

def test_monthly_uses_exit_month_and_ignores_sealed_year():
    M = L.monthly([{"t_exit": "2021-01-05", "pnl_pct": 3.0}, {"t_exit": "2021-01-20", "pnl_pct": -1.0}, {"t_exit": "2026-01-02", "pnl_pct": 50.0}])
    assert round(M[0][0], 9) == 0.2 and M[0][1:] == (3.0, 1.0, 2) and sum(x[3] for x in M) == 2

def test_rel_rank_and_deflation_gets_harder_with_more_trials():
    assert L.rel_rank(3, [1, 2, 3]) == 1.0 and L.rel_rank(1, [1, 2, 3]) == 0.0
    r = [1.0, -0.5, 0.8, 0.2] * 15
    assert L.deflated_sharpe(r, 0.1, 10)["p"] > L.deflated_sharpe(r, 0.1, 10000)["p"]
