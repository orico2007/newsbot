from lab_openbook import book_value, walk

PX = {("A", "d1"): 100, ("A", "d2"): 90, ("A", "d3"): 110, ("B", "d2"): 50, ("B", "d3"): 55}
close = lambda s, d: PX[(s, d)]

def T(sym, t, te): return dict(sym=sym, t=t, t_exit=te, score=1)

def test_book_value():
    assert book_value([], "d2", close) is None
    assert round(book_value([T("A", "d1", "d3")], "d2", close), 6) == -10

def test_walk_blocks_new_entries_into_a_red_book_and_drops_closed_positions():
    trades = [T("A", "d1", "d3"), T("B", "d2", "d3")]
    out = walk(trades, close, lambda b: b["book"] is None or b["book"] > -2, lambda s: None)
    assert [t["sym"] for t in out] == ["A"]
    out = walk(trades, close, lambda b: True, lambda s: None)
    assert [t["sym"] for t in out] == ["A", "B"] and out[1]["nopen"] == 1 and out[1]["allred"]
    done = walk([T("A", "d1", "d2"), T("B", "d2", "d3")], close, lambda b: True, lambda s: None)
    assert done[1]["book"] is None and done[1]["nopen"] == 0
