import lab_patternbook as P

def _t(sym, day, end, kind, score=1):
    return {"sym": sym, "t": day, "t_exit": end, "kind": kind, "score": score, "w": 0.1, "pnl_pct": 1.0, "path": {end: 1.0}}

DAYS = ["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07"]

def test_live_sharing_blocks_mr_by_sector_and_own_counting_frees_it():
    pat = [_t("AAPL", DAYS[0], DAYS[3], "pat"), _t("MSFT", DAYS[0], DAYS[3], "pat")]
    mr = [_t("CRM", DAYS[1], DAYS[2], "mr")]
    assert not [t for t in P.joint(mr, pat, DAYS)[0] if t["kind"] == "mr"]
    assert [t for t in P.joint(mr, pat, DAYS, mr_counts="sector")[0] if t["kind"] == "mr"]

def test_mr_goes_first_on_the_same_day_and_pattern_cap_holds():
    mr = [_t("CRM", DAYS[0], DAYS[3], "mr")]
    pat = [_t("CRM", DAYS[0], DAYS[3], "pat", 3), _t("JPM", DAYS[0], DAYS[3], "pat", 2), _t("XOM", DAYS[0], DAYS[3], "pat", 1)]
    taken, _ = P.joint(mr, pat, DAYS, pat_cap=1)
    assert [(t["sym"], t["kind"]) for t in taken] == [("CRM", "mr"), ("JPM", "pat")]

def test_stop_is_checked_before_target_and_gap_fills_at_open():
    bars = [{"t": DAYS[0], "o": 100, "h": 100, "l": 100, "c": 100}, {"t": DAYS[1], "o": 90, "h": 130, "l": 89, "c": 120}]
    pnl, j, path = P.run_exit(bars, 0, 95.0, 110.0, 2.0)
    assert j == 1 and -10.2 < pnl < -10.0 and path[DAYS[1]] == pnl

def test_curve_marks_open_positions():
    t = dict(_t("AAPL", DAYS[0], DAYS[2], "pat"), path={DAYS[1]: -10.0, DAYS[2]: 5.0})
    eq = [v for _, v in P.curve([t], DAYS)]
    assert [round(v, 2) for v in eq] == [100.0, 99.0, 100.5, 100.5]
