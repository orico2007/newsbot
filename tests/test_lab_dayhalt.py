import lab_dayhalt as D
from lab_smallacct import simulate

CAL = ["d1", "d2", "d3"]
CLOSES = {"A": {"d1": 100.0, "d2": 80.0, "d3": 80.0}, "B": {"d1": 50.0, "d2": 50.0, "d3": 50.0}}
T = [dict(sym="A", t="d1", t_exit="d3", pnl_pct=-20.0, px=100.0), dict(sym="B", t="d2", t_exit="d3", pnl_pct=1.0, px=50.0)]
KW = dict(cash0=1000.0, size_pct=25, max_pos=4, per_day=2, gross_pct=95)

def test_threshold_matches_risk_gate():
    assert D.halted(-2.0, 2) and D.halted(-2.5, 2)
    assert not D.halted(-1.99, 2) and not D.halted(-9, None)

def test_halt_blocks_entry_on_losing_day():
    # A is 20% of equity (2 whole shares) and falls 20% on d2: account -4%
    on, off = D.sim(T, CLOSES, CAL, limit=2.0, **KW), D.sim(T, CLOSES, CAL, **KW)
    assert [t["sym"] for t in off["taken"]] == ["A", "B"]
    assert [t["sym"] for t in on["taken"]] == ["A"] and [t["sym"] for t in on["blocked"]] == ["B"]

def test_no_halt_equals_reference_simulator_and_extra_book_can_halt():
    assert D.sim(T, CLOSES, CAL, **KW)["curve"] == simulate(T, CLOSES, CAL, **KW)["curve"]
    r = D.sim(T[1:], CLOSES, CAL, limit=2.0, extra={"d2": -2.1}, **KW)
    assert not r["taken"] and len(r["blocked"]) == 1

def test_intraday_low_mark_is_stricter():
    lows = {"A": {"d2": 70.0}}
    flatc = {"A": {"d1": 100.0, "d2": 100.0}, "B": CLOSES["B"]}
    assert len(D.sim(T, flatc, CAL, limit=2.0, **KW)["blocked"]) == 0
    assert len(D.sim(T, flatc, CAL, limit=2.0, lows=lows, **KW)["blocked"]) == 1
