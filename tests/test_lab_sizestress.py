import lab_sizestress as S

CAL = ["2025-01-02", "2025-01-03", "2025-01-06"]
def trade(sym, t="2025-01-02", t_exit="2025-01-06", pnl=10.0, **kw):
    return dict(sym=sym, t=t, t_exit=t_exit, pnl_pct=pnl, px=100.0, score=0, **kw)

def test_marks_open_positions_daily():
    R = S.simulate([trade("AAA")], {"AAA": {"2025-01-03": 50.0}}, CAL, 20)
    assert R["curve"] == [100.0, 100.0, 90.0, 102.0]          # -10 on paper, +2 at exit
    assert round(S.max_dd(R["curve"]), 1) == 10.0

def test_gross_cap_trims_and_drops():
    R = S.simulate([trade(s) for s in ("AAA", "BBB", "CCC", "DDD")], {}, CAL, 33, sector_cap=0)
    assert [round(t["cost"]) for t in R["taken"]] == [33, 33, 24]
    assert R["short"] == 2

def test_size_multiplier():
    R = S.simulate([trade("AAA", m=1.5)], {}, CAL, 10)
    assert R["taken"][0]["cost"] == 15.0

def test_daily_loss_halt_blocks_entries():
    T = [trade("AAA"), trade("BBB", t="2025-01-03")]
    closes = {"AAA": {"2025-01-03": 80.0}}
    assert [t["sym"] for t in S.simulate(T, closes, CAL, 20)["taken"]] == ["AAA"]
    assert len(S.simulate(T, closes, CAL, 20, halt=0)["taken"]) == 2
