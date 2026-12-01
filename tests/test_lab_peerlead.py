import lab_peerlead as P

def test_filled_carries_gaps_and_rejects_too_many():
    c = [10.0, 11.0, 12.0]
    assert P.filled([0, None, 2] + [2] * 37, c)[:3] == [10.0, 10.0, 12.0]
    assert P.filled([None, 1, 2], c) is None
    assert P.filled([0, None, None, 2], c) is None

def test_residual_removes_market():
    mkt = [.01, -.02, .015, -.005, .02]
    res = P.residual_returns([2 * m + .001 for m in mkt], mkt)
    assert max(map(abs, res)) < 1e-12

def test_top_peers_excludes_self_and_negative_links():
    U = {s: P.unit(v) for s, v in {"A": [1, 2, 3, 4], "B": [1, 2, 3, 5], "C": [4, 3, 2, 1]}.items()}
    peers = P.top_peers(U, k=2)
    assert [t for t, _ in peers["A"]] == ["B"]
    assert peers["C"] == []

def test_links_use_no_data_after_the_date():
    import random
    rng = random.Random(1)
    cal = [f"d{i:04}" for i in range(40)]
    def walk():
        p = [100.0]
        for _ in range(39): p.append(p[-1] * (1 + rng.gauss(0, .02)))
        return p
    AS = {f"S{k}": {"t": cal, "c": walk()} for k in range(65)}
    spy = {"t": cal, "c": walk()}
    IX = {s: {d: i for i, d in enumerate(cal)} for s in AS}
    before = P.Links(AS, IX, set(AS), cal, spy, look=20).peers(cal[25])
    for A in AS.values(): A["c"][26:] = [1.0 + rng.random() for _ in range(14)]
    assert before and P.Links(AS, IX, set(AS), cal, spy, look=20).peers(cal[25]) == before

def test_wavg_weights_by_correlation():
    assert abs(P.wavg([("A", .6), ("B", .2), ("Z", .9)], {"A": 4.0, "B": 0.0}) - 3.0) < 1e-9
