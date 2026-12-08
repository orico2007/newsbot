import lab_mcclellan26 as M

def test_verdict_rule_is_the_preregistered_one():
    assert M.TH == -10 and M.MIN_SKIPPED == 8
    assert M.verdict(7, 9, 1, 9, 1) == "INCONCLUSIVE"
    assert M.verdict(8, 4.1, 4.0, 5.0, 4.9) == "PASS"
    assert M.verdict(8, 4.1, 4.0, 4.9, 5.0) == "FAIL"
    assert M.verdict(8, 4.0, 4.0, 5.0, 4.9) == "FAIL"
