import numpy as np
import lab_leadlag as L

def test_leader_scores_above_follower():
    g = np.random.default_rng(1)
    x = g.standard_normal(301)
    R = np.column_stack([x[1:], x[:-1], g.standard_normal(300)])   # column 0 leads column 1 by a day
    for kind in ("levy", "lag1"):
        s = L.leadness(R, kind)
        assert s.argmax() == 0 and s[0] > s[1]      # the unrelated column 2 can fall on either side

def test_split_takes_both_ends():
    ld, fl = L.split(np.array([3., 1., 5., 2., 4.]))
    assert list(ld) == [2] and list(fl) == [1]

def test_matrix_returns_align_on_dates():
    dates, syms, R = L.matrix({"B": (["d1", "d3"], [1, 2]), "A": (["d1", "d2", "d3"], [10, 11, 11])})
    assert syms == ["A", "B"] and abs(R[1, 0] - 0.1) < 1e-12 and np.isnan(R[2, 1])
