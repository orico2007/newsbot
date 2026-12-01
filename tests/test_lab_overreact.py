import lab_overreact as L


def test_month_back_crosses_years():
    assert L.month_back("2025-01", 1) == "2024-12"
    assert L.month_back("2025-03", 14) == "2024-01"


def test_monthly_return_and_dollar_volume():
    A = {"t": ["2025-01-30", "2025-01-31", "2025-02-03", "2025-02-28"], "c": [9.0, 10.0, 11.0, 12.0], "v": [1, 1, 2, 3]}
    m = L.monthly(A)
    assert list(m) == ["2025-02"]                       # the first month has no prior close
    assert abs(m["2025-02"][0] - 0.2) < 1e-12 and m["2025-02"][1] == 58.0


def test_overreaction_weights_skip_and_missing():
    # latest formation month weighted J; the skipped month must not matter
    M = {"2025-04": (-0.5, 1e9), "2025-03": (0.1, 10), "2025-02": (-0.1, 10), "2025-01": (0.0, 10)}
    assert L.overreaction(M, "2025-04", J=3) == (3 * 10 - 2 * 10) / 10
    assert L.overreaction(M, "2025-04", J=2, skip=0) != L.overreaction(M, "2025-04", J=2)
    assert L.overreaction(M, "2025-04", J=3, volume=False) == 3 - 2
    assert L.overreaction(M, "2025-04", J=4) is None
