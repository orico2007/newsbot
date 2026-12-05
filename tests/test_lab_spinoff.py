import lab_spinoff as S

def bars(rows): return [dict(t=d, o=o, h=o + 1, l=o - 1, c=c, v=10) for d, o, c in rows]

SPY = bars([("2024-04-01", 100, 100), ("2024-04-02", 101, 101), ("2024-04-03", 101, 101)])

def test_back_adjust_removes_the_step_relative_to_spy():
    B = {"SPY": SPY, "GE": bars([("2024-04-01", 200, 200), ("2024-04-02", 161.6, 160), ("2024-04-03", 160, 161)])}
    out, applied = S.back_adjust(B, [("GE", "2024-04-02")])
    assert round(applied[0][2], 6) == 0.8
    assert round(out["GE"][0]["c"], 6) == 160 and out["GE"][0]["v"] == 10
    assert out["GE"][1:] == B["GE"][1:]
    assert B["GE"][0]["c"] == 200  # the input is not changed

def test_missing_symbol_or_date_is_skipped():
    B = {"SPY": SPY, "GE": bars([("2024-04-01", 200, 200)])}
    assert S.back_adjust(B, [("GE", "2024-04-02"), ("XX", "2024-04-02")])[1] == []

def test_polluted_counts_sessions_since_the_event():
    d = {"GE": ["2024-04-01", "2024-04-02", "2024-04-03"]}
    ev = [("GE", "2024-04-02")]
    assert S.polluted("GE", "2024-04-03", d, ev) == 1
    assert S.polluted("GE", "2024-04-01", d, ev) is None
    assert S.polluted("T", "2024-04-03", d, ev) is None

def test_inject_creates_the_step_only_before_the_bar():
    b = bars([("a", 90, 90), ("b", 90, 90)])
    out = S.inject(b, 1, 0.1)
    assert round(out[0]["c"], 6) == 100 and out[1] == b[1] and b[0]["c"] == 90
