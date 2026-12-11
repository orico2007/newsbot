from lab_attention import day_lists, counts, group

def test_day_lists_takes_both_tails():
    r = {c: i for i, c in enumerate("ABCDEFGHIJ")}
    assert day_lists(r) == ({"H", "I", "J"}, {"A", "B", "C"})
    assert day_lists({"A": 1, "B": 2}) == (set(), set())  # too few names to fill both lists

def test_counts_window_and_groups():
    dates = ["d0", "d1", "d2", "d3"]
    L = {"d1": ({"X"}, set()), "d2": (set(), {"X"}), "d3": ({"X"}, set())}
    assert counts(L, dates, 3, "X", n=3) == (2, 1)
    assert counts(L, dates, 2, "X", n=2) == (1, 1)  # the later day d3 is not seen
    assert counts(L, dates, 2, "X", n=3) is None
    assert [group(x) for x in ((0, 0), (1, 0), (0, 2), (1, 1))] == ["never", "winner", "loser", "both"]
