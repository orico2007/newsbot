import lab_oos_wide as W

def test_split_factor_bands():
    assert W.split_factor(0.50) == 0.5 and W.split_factor(0.668) == 2 / 3 and W.split_factor(0.333) == 1 / 3
    assert W.split_factor(0.73) == 1.0 and W.split_factor(1.10) == 1.0 and W.split_factor(0.57) == 1.0
    assert W.split_factor(7.8) == 8.0

def test_adjust_removes_split_and_keeps_returns():
    out, n = W.adjust([100.0, 102.0, 51.0, 52.0])          # 2:1 split between bar 1 and bar 2
    assert n == 1 and out == [50.0, 51.0, 51.0, 52.0]
    out, n = W.adjust([2.0, 2.0, 16.0])                    # 1:8 reverse split
    assert n == 1 and out == [16.0, 16.0, 16.0]

def test_alignment_is_one_when_stock_is_the_index():
    d = ["a", "b", "c", "d"]; c = [10.0, 11.0, 10.5, 12.0]
    assert abs(W.alignment(d, {"X": c}, d, c) - 1) < 1e-9
