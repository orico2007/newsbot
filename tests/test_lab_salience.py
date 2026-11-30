import lab_salience as S

def test_salience_grows_with_distance_from_market():
    assert S.salience(0.01, 0.01) == 0
    assert S.salience(-0.10, 0.0) > S.salience(-0.02, 0.0) > 0

def test_st_sign_follows_the_salient_day():
    mkt = [0.0] * 20
    crash = [0.001] * 19 + [-0.12]
    pop = [-0.001] * 19 + [0.12]
    assert S.st_value(crash, mkt) < 0 < S.st_value(pop, mkt)
    assert abs(S.st_value(crash, mkt, delta=1.0)) < 1e-12  # delta=1: no distortion

def test_residual_is_orthogonal_to_controls():
    x = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    z = [2.0, 1.0, 4.0, 3.0, 6.0, 4.0]
    y = [3 + 2 * a - b + e for a, b, e in zip(x, z, [0.1, -0.2, 0.0, 0.3, -0.1, -0.1])]
    r = S.residual(y, x, z)
    assert abs(sum(r)) < 1e-9 and abs(sum(a * b for a, b in zip(r, x))) < 1e-9 and abs(sum(a * b for a, b in zip(r, z))) < 1e-9
    assert max(map(abs, S.residual([2 * a + 1 for a in x], x))) < 1e-9

def test_pick_takes_the_asked_tail():
    c = [dict(k=i) for i in range(10)]
    assert [t["k"] for t in S.pick(c, "k", False)] == [0, 1]
    assert [t["k"] for t in S.pick(c, "k", True)] == [9, 8]
