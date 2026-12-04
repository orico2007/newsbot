import lab_distdays26 as M

def test_verdict_rule_is_the_preregistered_one():
    assert M.verdict(14, -5.0, 9, 1) == "INCONCLUSIVE"
    assert M.verdict(15, -0.1, 4.1, 4.0) == "PASS"
    assert M.verdict(15, 0.1, 4.1, 4.0) == "FAIL"
    assert M.verdict(15, -0.1, 4.0, 4.0) == "FAIL"
