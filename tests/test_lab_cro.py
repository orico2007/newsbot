import lab_cro as C

def prices(rets):
    c = [100.0]
    for r in rets: c.append(c[-1] * (1 + r))
    return c

def test_old_gains_recent_losses_is_positive_cro():
    c = prices([0.03, 0.02, 0.01, -0.01, -0.02])
    assert C.cro(c, len(c) - 1, 5) > 0.9
    c = prices([-0.02, -0.01, 0.01, 0.02, 0.03])
    assert C.cro(c, len(c) - 1, 5) < -0.9

def test_cro_needs_a_full_window_and_variation():
    assert C.cro([1, 2, 3], 2, 3) is None
    assert C.cro([100.0] * 10, 9, 5) is None

def test_cro_uses_no_future_bar():
    c = prices([0.03, -0.01, 0.02, -0.02, 0.01])
    assert C.cro(c, 4, 4) == C.cro(c[:5], 4, 4)

def test_residual_removes_the_linear_part():
    assert all(abs(v) < 1e-9 for v in C.residual([2, 4, 6, 8], [1, 2, 3, 4]))
