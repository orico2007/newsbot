import lab_newsy as N

def test_signals_use_only_completed_months():
    R = {(2024, 11): -1.0, (2025, 1): 2.0, (2024, 10): 3.0}
    assert N.held("paper", R, 2025, 1) and N.held("comp1", R, 2025, 1)   # prev repetitive < 0; prev newsy > 0
    assert N.held("paper", R, 2025, 2)                                    # this quarter's newsy month > 0
    assert not N.held("paper", R, 2025, 3) and not N.held("comp4", {}, 2025, 3)
    assert not N.held("paper", {}, 2025, 2)                               # missing signal -> cash

def test_monthly_returns_and_sleeve_costs():
    R = N.monthly([("2025-01-31", 100.0), ("2025-02-27", 105.0), ("2025-02-28", 110.0), ("2025-03-31", 99.0)])
    assert round(R[(2025, 2)], 6) == 10.0 and round(R[(2025, 3)], 6) == -10.0
    s = N.sleeve(R, [(2025, 2), (2025, 3)], [True, False])
    assert round(s["ret"], 3) == round((1.0995 * 0.9995 - 1) * 100, 3)
