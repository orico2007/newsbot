import lab_macroday as M

CAL = ["2023-04-05", "2023-04-06", "2023-04-10", "2023-04-11", "2023-04-12"]

def test_holiday_release_maps_to_next_session():
    assert M.sessions_of(CAL, ["2023-04-07", "2023-04-12", "2023-04-20", "2022-01-01"]) == {"2023-04-10", "2023-04-12"}

def test_near_looks_only_at_sessions_after_the_day():
    SI = {d: i for i, d in enumerate(CAL)}
    assert M.near(CAL, SI, "2023-04-06", {"2023-04-12"}, 3)
    assert not M.near(CAL, SI, "2023-04-06", {"2023-04-12"}, 2)
    assert not M.near(CAL, SI, "2023-04-12", {"2023-04-12"}, 3)

def test_one_day_trade_pays_slippage_both_sides():
    r = M.trade({"c": [100.0, 101.0], "t": ["a", "b"]}, 0, 0.05)
    assert round(r["pnl_pct"], 4) == round((101 * 0.9995 / (100 * 1.0005) - 1) * 100, 4) and r["t_exit"] == "b"

def test_beta_needs_full_window_and_recovers_slope():
    m = [(-1) ** i * 0.01 + i * 1e-5 for i in range(120)]
    assert M.beta([2 * x for x in m[:100]], m[:100]) is None
    assert round(M.beta([2 * x for x in m], m), 6) == 2.0

def test_date_lists_are_sorted_and_unique():
    for L in (M.CPI, M.JOBS):
        assert L == sorted(set(L))
