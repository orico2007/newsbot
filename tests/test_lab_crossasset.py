import lab_crossasset as X

def bars(v): return [{"t": f"2025-01-{i+1:02d}", "c": c} for i, c in enumerate(v)]

def test_state_uses_no_future_values():
    s = X.closes(bars([1, 2, 3, 4, 5, 6]))
    assert X.above_sma(s[:4], 3) == {k: v for k, v in X.above_sma(s, 3).items() if k <= s[3][0]}
    assert X.change(s, 2)["2025-01-03"] == 200.0

def test_ratio_only_on_common_dates():
    assert X.aligned(bars([2, 4, 6]), bars([1, 2])) == [("2025-01-01", 2.0), ("2025-01-02", 2.0)]
