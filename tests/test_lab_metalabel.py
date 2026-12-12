import numpy as np
import lab_metalabel as M

def rows(n, t_exit, win_if_positive=True):
    out = []
    for k in range(n):
        x = 1.0 if k % 2 else -1.0
        out.append(dict(x=[x], pnl_pct=(1.0 if (x > 0) == win_if_positive else -1.0), t=t_exit, t_exit=t_exit))
    return out

def test_logistic_learns_the_sign():
    m, s = M.scale([[-1.0], [1.0]] * 50)
    w = M.fit_logistic(M.design([[-1.0], [1.0]] * 50, m, s), [0, 1] * 50, 1.0)
    assert w[1] > 1 and abs(w[0]) < 1e-6

def test_walk_forward_only_uses_trades_closed_before_the_month():
    pool = rows(20, "2023-01-10") + rows(200, "2023-02-05", win_if_positive=False)
    target = [dict(x=[1.0], t="2023-02-20"), dict(x=[1.0], t="2023-03-01")]
    early, late = M.walk_forward(pool, target, lam=1.0, min_train=10)
    assert early[0] > 0 and late[0] < 0            # February does not see February's exits
    assert M.walk_forward(pool, target[:1], min_train=300) == [None]

def test_skip_and_tilt_leave_unscored_signals_alone():
    T = [dict(t="a", pnl_pct=1.0, R=1.0, _m=1.0, score=0), dict(t="b", pnl_pct=2.0, R=1.0, _m=1.5, score=0)]
    P = [None, (0.1, 0.5, 0.6)]
    assert M.keep_above(T, P, 1) == T[:1]
    assert M.tilt(T, [None, (0.9, 0.5, 0.6)])[1]["pnl_pct"] == 2.0      # already at the 1.5x clip
    assert abs(M.tilt(T, P)[1]["pnl_pct"] - 2.0 * 1.125 / 1.5) < 1e-9
    assert M.rank_by(T, P)[1]["score"] == 0.1 and M.auc([1, 2, 3], [False, False, True]) == 1.0
