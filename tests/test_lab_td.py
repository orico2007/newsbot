import lab_td as T


def test_td_count_consecutive_closes_below_close_four_back():
    c = [10, 10, 10, 10, 9, 9, 9, 9, 8, 8, 10, 7]
    cnt = T.td_count(c)
    assert cnt[:4] == [0, 0, 0, 0]
    assert cnt[4:10] == [1, 2, 3, 4, 5, 6]     # 9<10 x4, then 8<9 x2
    assert cnt[10] == 0                         # 10 >= close 4 back (9): count resets
    assert cnt[11] == 1


def test_perfection_low_of_bar8_or_9_below_bars_6_and_7():
    assert T.perfected([5, 5, 4, 4.5], 3)       # min(4.5, 4)=4 <= min(5, 5)
    assert not T.perfected([3, 5, 4, 4.5], 3)   # 4 > 3
