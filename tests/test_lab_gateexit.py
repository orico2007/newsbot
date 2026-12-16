import lab_gateexit as L

def test_gate_off_days():
    d = [str(i) for i in range(6)]
    assert L.gate_off_days(d, [1, 2, 3, 4, 1, 9], n=3) == {"4"}

def test_cut_exit_moves_only_matching_exits():
    A = {"c": [100, 90, 95, 105], "t": ["a", "b", "c", "d"]}
    r = {"pnl_pct": 5.0, "R": 0.5, "held": 3, "te": "d", "t_exit": "d"}
    x = L.cut_exit(A, 0, r, {"b"}, "all")
    assert (x["te"], x["t_exit"], x["held"]) == ("b", "b", 1) and x["pnl_pct"] < -9
    assert L.cut_exit(A, 0, r, {"b"}, "winners") is r
    assert L.cut_exit(A, 0, r, {"d"}, "all") is r      # normal exit day: unchanged
