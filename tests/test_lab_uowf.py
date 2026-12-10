from lab_uowf import expanding_skip, trailing_cuts, upper_tercile

def test_expanding_skip_uses_only_earlier_days():
    T = [{"t": f"2024-01-0{i}", "v": v} for i, v in ((1, 1), (2, 2), (3, 3), (4, 9), (4, 0))]
    kept = expanding_skip(T, lambda t: t["v"], warmup=3)
    assert [t["v"] for t in kept] == [1, 2, 3, 0]          # 9 is above the top third of 1,2,3; same-day 0 is not in its past

def test_trailing_cuts_exclude_current_value():
    s = [(str(i), i) for i in range(6)]
    assert trailing_cuts(s, 3)["3"] == upper_tercile([0, 1, 2]) == 2
