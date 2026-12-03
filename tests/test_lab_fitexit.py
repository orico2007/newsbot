import lab_fitexit as F

def test_fit_now_on_a_straight_line_is_the_last_close():
    c = [float(i) for i in range(30)]
    assert abs(F.fit_now(c, 25) - 25.0) < 1e-9

def test_sim_exit_leaves_on_the_first_day_the_rule_is_true():
    n = 12
    A = {"c": [100.0 + i for i in range(n)], "o": [100.0 + i for i in range(n)], "l": [99.0 + i for i in range(n)], "h": [101.0 + i for i in range(n)],
         "atr": [2.0] * n, "t": [f"2025-01-{i + 1:02d}" for i in range(n)]}
    r = F.sim_exit(A, 2, lambda A, i, j: j == i + 3)
    assert r["held"] == 3 and r["te"] == "2025-01-06" and r["pnl_pct"] > 0
