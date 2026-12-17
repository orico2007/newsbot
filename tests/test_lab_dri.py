import lab_dri as D

def _A(c):
    return dict(c=c, t=[str(i) for i in range(len(c))])

def test_features_order_and_rank():
    A = _A([100, 101, 99.99, 102.9897])            # +1%, -1%, +3%
    M = {"1": 0.0, "2": 0.0, "3": 0.01}
    chrono, ranked = D.features(A, 3, M, n=3)
    assert [round(x, 4) for x in chrono] == [0.02, -0.01, 0.01]
    assert [round(x, 4) for x in ranked] == [0.02, 0.01, -0.01]
    assert D.features(A, 2, M, n=3) is None

def test_training_uses_only_known_targets():
    data = [("2021-01-29", "2021-02-26"), ("2021-02-26", "2021-03-31"), ("2021-03-31", "2021-04-30")]
    assert D.train_rows(data, "2021-03-31") == data[:2]

def test_zscores_constant_forecast_is_neutral():
    assert D.zscores([0.5, 0.5, 0.5]) == [0.0, 0.0, 0.0]
    assert D.zscores([1, 3]) == [-1.0, 1.0]
