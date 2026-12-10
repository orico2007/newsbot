import lab_alpha101 as L

def _A(n=12):
    A = dict(o=[10.0] * n, h=[11.0] * n, l=[9.0] * n, c=[10.0] * n, v=[100 + i for i in range(n)], atr=[1.0] * n,
             t=[f"2022-01-{i + 1:02}" for i in range(n)])
    return A

def test_pct_rank_ties():
    assert L.pct_rank({"a": 1, "b": 2, "c": 2}) == {"a": 0.0, "b": 0.75, "c": 0.75}

def test_alphas_signs_and_no_lookahead():
    A = _A(); i = 10
    A["o"][i], A["c"][i] = 10.0, 9.0                       # closed at the low after falling
    r = L.raw_alphas(A, i)
    assert r["a101"] < 0 and r["a33"] > 0 and r["a54"] == 0 and r["a12"] > 0 and r["a6"] is None
    A["c"][i + 1] = 99.0
    assert L.raw_alphas(A, i) == r

def test_trade_hold_stop_and_cost():
    A = _A()
    t = L.mk(A, 2)
    assert t["held"] == 5 and -0.11 < t["pnl_pct"] < -0.09
    A["l"][4] = 5.0
    s = L.mk(A, 2)
    assert s["held"] == 2 and s["pnl_pct"] < -39
    assert L.mk(A, 8) is None
