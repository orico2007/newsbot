import lab_secgate as G

def test_ew_index_averages_member_returns_and_needs_members():
    a = (["d1", "d2", "d3"], [10, 11, 11]); b = (["d1", "d2"], [20, 20])
    dates, c = G.ew_index([a, b], min_members=2)
    assert dates == ["d2"] and abs(c[0] - 105) < 1e-9

def test_states_and_pick():
    dates = [f"d{i}" for i in range(6)]
    S = {"X": G.states(dates, [1, 1, 1, 1, 1, 2], dict(zip(dates, [1] * 6)), n=3, rs=2)}
    assert S["X"]["d5"] == (True, True) and S["X"]["d4"] == (False, False) and "d1" not in S["X"]
    off = [{"sym": "a", "t": "d5"}, {"sym": "a", "t": "d4"}, {"sym": "a", "t": "d1"}, {"sym": "b", "t": "d5"}]
    assert G.pick(off, S, {"a": "X"}, "P1 sector>200d") == [off[0]]
    assert G.pick(off, S, {"a": "X"}, "V3 sector<=200d (control)") == [off[1]]
