import lab_coskew as L

def test_coskew_sign_and_guards():
    m = [-0.03, -0.01, 0.0, 0.01, 0.03] * 4
    assert L.coskew([-(x * x) for x in m], m) < 0 < L.coskew([x * x for x in m], m)
    assert L.coskew([2 * x for x in m], m) is None  # pure beta: no residual
    assert L.coskew([0.1], [0.1]) is None

def test_feature_excludes_signal_day():
    d = [f"2024-01-{i:02d}" for i in range(1, 12)]
    c = [100, 101, 99, 102, 103, 100, 104, 105, 103, 106, 1]
    sret = {x: (0.01 if i % 2 else -0.02) + i * 0.001 for i, x in enumerate(d)}
    a = L.feature(d, c, sret, 10, n=8)
    assert a is not None and a == L.feature(d, c[:10] + [500], sret, 10, n=8)
    assert L.feature(d, c, sret, 5, n=8) is None
