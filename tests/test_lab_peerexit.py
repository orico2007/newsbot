import lab_peerexit as L

def bars():
    n = 8
    return {"c": [100, 99, 99.5, 101, 102, 103, 104, 105], "o": [100] * n, "h": [101, 100, 100, 102, 103, 104, 105, 106],
            "l": [99, 98, 98, 99, 100, 101, 102, 103], "atr": [2] * n, "t": [f"2024-01-{d:02d}" for d in range(2, 2 + n)]}

def test_extra_and_wait():
    A = bars()
    assert L.sim(A, 0, 4, 7)["held"] == 3                                  # first close above the prior high
    assert L.sim(A, 0, 4, 7, extra=lambda j: j == 1)["held"] == 1          # extra exit comes first
    assert L.sim(A, 0, 4, 7, wait=lambda j: True)["held"] == 7             # vetoed until the time limit
    A["l"][1] = 80
    assert L.sim(A, 0, 4, 7, extra=lambda j: True)["pnl_pct"] < -7         # stop keeps priority

def test_peer_gain():
    AS = {"a": {"c": [10, 11]}, "b": {"c": [20, 20]}}
    ix = {s: {"d0": 0, "d1": 1} for s in AS}
    assert abs(L.peer_gain(AS, ["a", "b"], ix, "d0", "d1") - 5) < 1e-9
    assert L.peer_gain(AS, ["a"], ix, "d0", "d1") is None
