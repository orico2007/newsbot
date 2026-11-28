import copy
from lab_smallacct import simulate
from lab_stopcap import live_accepts
from helpers import R

def _t(sym, px, t="2025-01-02", ex="2025-01-06", pnl=10.0):
    return {"sym": sym, "px": px, "t": t, "t_exit": ex, "pnl_pct": pnl, "score": 0}

CAL = ["2025-01-02", "2025-01-03", "2025-01-06"]

def test_whole_shares_skip_unaffordable_and_round_down():
    R = simulate([_t("AAA", 500.0), _t("BBB", 100.0)], {}, CAL)          # $375 slot
    assert [p["sym"] for p in R["taken"]] == ["BBB"] and R["taken"][0]["qty"] == 3 and R["skipped"] == 1
    assert round(R["curve"][-1][1], 2) == 1530.0

def test_gross_cap_shrinks_the_fourth_position():
    T = [_t(s, 1.0) for s in ("A1", "A2", "A3", "A4")]
    R = simulate(T, {}, CAL, per_day=4)
    assert sum(p["cost"] for p in R["taken"]) <= 0.95 * 1500 and len(R["taken"]) == 4

def test_drawdown_curve_is_marked_to_market():
    R = simulate([_t("AAA", 100.0, pnl=0.0)], {"AAA": {"2025-01-03": 80.0}}, CAL)
    assert R["curve"][1][1] == 1500 - 3 * 20

def test_live_risk_gate_rejects_wide_mr_stops():
    r = copy.deepcopy(R); r["swing"]["long"]["max_stop_pct"] = 12
    assert live_accepts(r, 100.0, 2.9)          # 4 ATR = 11.6%
    assert not live_accepts(r, 100.0, 3.1)      # 4 ATR = 12.4%
