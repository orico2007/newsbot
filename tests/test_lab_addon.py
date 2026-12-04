import lab_addon as A

def t(sym, d, end, pnl=1.0):
    return dict(sym=sym, t=d, t_exit=end, pnl_pct=pnl, score=0)

SIGNALS = [t("AAA", "2024-01-02", "2024-01-10"), t("AAA", "2024-01-03", "2024-01-10", 2.0), t("AAA", "2024-01-04", "2024-01-10")]

def test_one_unit_skips_repeat_signals():
    assert [x["t"] for x in A.take(SIGNALS)] == ["2024-01-02"]

def test_two_units_adds_once_and_marks_it():
    assert [(x["t"], x["unit"]) for x in A.take(SIGNALS, units=2)] == [("2024-01-02", 1), ("2024-01-03", 2)]

def test_filter_and_half_size_apply_to_add_ons_only():
    out = A.take(SIGNALS, units=2, add_size=0.5, add_ok=lambda new, held: new["t"] == "2024-01-04")
    assert [(x["t"], x["pnl_pct"]) for x in out] == [("2024-01-02", 1.0), ("2024-01-04", 0.5)]
    assert A.deployed(out) == 1.5
