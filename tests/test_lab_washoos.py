import lab_washoos as L

def test_ages_and_episodes_use_no_later_days():
    b = {"d1": .2, "d2": .05, "d3": .1, "d4": .3, "d5": .0, "d6": .5}
    age = L.ages(b)
    assert age == {"d1": 1, "d2": 0, "d3": 1, "d4": 2, "d5": 0, "d6": 1}
    assert L.episodes(age) == {"d1": "d1", "d3": "d3", "d4": "d3", "d6": "d6"}
    assert L.ages({k: b[k] for k in ("d1", "d2", "d3")}) == {k: age[k] for k in ("d1", "d2", "d3")}

def test_tilt_and_gap():
    T = [{"pnl_pct": 4.0, "R": 1.0, "old": True}, {"pnl_pct": -2.0, "R": -0.5, "old": False}]
    X = L.tilt(T, "old")
    assert [t["pnl_pct"] for t in X] == [5.0, -1.5] and T[0]["pnl_pct"] == 4.0
    assert L.gap(T, "old") == 6.0 and L.gap(T[:1], "old") is None

def test_day_shuffle_and_episode_boot():
    T = [{"t": f"d{i}", "ep": f"e{i}", "pnl_pct": 1.0 if i < 5 else -1.0, "old": i < 5} for i in range(10)]
    assert L.day_shuffle(T, "old", draws=200) < 0.05
    lo, hi, n = L.episode_boot(T, "old", draws=200)
    assert (lo, hi, n) == (2.0, 2.0, 10)

def test_fresh_looks_only_back():
    A = {"c": [1.0] * 210, "r2": [None] * 210, "atr": [None] * 210, "s200": [None] * 210}
    assert L.fresh(A, 208)
