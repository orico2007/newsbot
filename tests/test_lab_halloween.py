import lab_halloween as H

def test_pf():
    assert H.pf([1, -1]) == 1.0
    assert H.pf([1]) == 99.0
