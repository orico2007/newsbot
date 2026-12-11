import numpy as np
from lab_hmm import walk_forward, forward, log_emit, expanding_high_vol

def series(n=400, seed=1):
    rng = np.random.default_rng(seed); st = np.array([(i // 50) % 2 for i in range(n)])
    X = rng.normal(0, 0.3, (n, 2)) + st[:, None] * 3.0
    return [f"{2000 + i // 240:04d}-{i // 20 % 12 + 1:02d}-{i % 20 + 1:02d}" for i in range(n)], X, st

def test_walk_forward_finds_the_high_state():
    d, X, st = series()
    P = walk_forward(d, X, 2, min_train=200, starts=2)
    assert d[199] not in P and d[200] in P
    assert np.mean([(P[d[i]] > 0.5) == bool(st[i]) for i in range(200, 400)]) > 0.95

def test_walk_forward_does_not_look_ahead():
    d, X, _ = series()
    a = walk_forward(d, X, 2, min_train=200, starts=2)
    Y = X.copy(); Y[300:] += 10
    b = walk_forward(d, Y, 2, min_train=200, starts=2)
    assert all(abs(a[x] - b[x]) < 1e-9 for x in d[200:300])

def test_forward_filter_uses_only_the_past():
    X = np.array([[0.0], [0.0], [5.0]]); mu = np.array([[0.0], [5.0]]); var = np.ones((2, 1))
    A = np.array([[0.9, 0.1], [0.1, 0.9]]); pi = np.array([0.5, 0.5])
    full, _ = forward(log_emit(X, mu, var), pi, A); short, _ = forward(log_emit(X[:2], mu, var), pi, A)
    assert np.allclose(full[:2], short)

def test_expanding_high_vol():
    out = expanding_high_vol(list("abcd"), [(1,), (2,), (3,), (0,)], min_train=2)
    assert out == {"c": 1.0, "d": 0.0}
