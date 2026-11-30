from lab_gateconfirm import gate_days


def test_confirm_and_band():
    c = [10, 10, 10, 12, 12, 9.9]; d = list("abcdef")
    g1 = gate_days(c, d, n=3); g2 = gate_days(c, d, confirm=2, n=3); gb = gate_days(c, d, band=15, n=3)
    assert g1["d"] and g1["e"] and not g1["f"]
    assert not g2["d"] and g2["e"] and not g2["f"]
    assert gb["f"] and not gb["a"]


def test_no_lookahead():
    c = [10, 10, 10, 12, 12]; d = list("abcde")
    assert gate_days(c[:4], d[:4], n=3) == {k: v for k, v in gate_days(c, d, n=3).items() if k != "e"}
