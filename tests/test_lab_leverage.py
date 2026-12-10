from lab_leverage import rho

def test_rho_sign_and_parts():
    c = [100, 98, 100, 98, 100]
    w = [0.01, 0.04, 0.01, 0.04, 0.01]  # range widens on down days, narrows on up days
    h = [p * (1 + x) for p, x in zip(c, w)]; l = c
    assert rho(h, l, c, 4, n=4, part="all") < -0.9
    assert rho(h, l, c, 4, n=4, part="up") < 0
    assert rho(h, l, c, 4, n=4, part="dn") < 0

def test_rho_needs_history_and_variation():
    c = [100, 101, 102]
    assert rho(c, c, c, 2, n=3) is None
    assert rho(c, c, c, 2, n=2) is None  # flat range: no variance change
