import lab_tugofwar as T


def test_split_compounds_overnight_and_intraday():
    o = [10, 11, 12.1]
    c = [10, 11, 11]
    on, intra = T.split(o, c, 2, 2)
    assert abs(on - (11 / 10 * 12.1 / 11 - 1)) < 1e-9
    assert abs(intra - (11 / 12.1 - 1)) < 1e-9
    assert abs((1 + on) * (1 + intra) - c[2] / c[0]) < 1e-9
    assert T.split(o, c, 1, 2) is None


def test_quintile_and_rank_and_offsets():
    cands = [{"x": i} for i in range(10)]
    assert [r["x"] for r in T.quintile(cands, "x")] == [9, 8]
    assert [r["x"] for r in T.quintile(cands, "x", top=False)] == [0, 1]
    assert T.quintile([], "x") == []
    assert T.pct_rank(3, [1, 2, 3, 4]) == 0.5
    assert T.offset_ends(list(range(50)), 3) == [3, 24, 45]


def test_overnight_only_charges_both_sides():
    AS = {"A": {"t": ["2024-01-01", "2024-01-02", "2024-01-03"], "c": [100, 100, 100]}}
    O = {"A": [100, 101, 99]}
    P = {("2024-01-01", "2024-01-03"): [{"sym": "A", "i": 0, "k": 2, "s": 1}]}
    years, total, mdd = T.overnight_only(P, AS, O, "s", True, 0)
    assert total == round((1.01 * 0.99 - 1) * 100, 1) and years["2024"] == total
    assert T.overnight_only(P, AS, O, "s", True, 5)[1] < total
