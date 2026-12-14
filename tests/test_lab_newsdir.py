import lab_newsdir as N

def A_of(n=120):
    c = [100 + (i % 2) * 0.5 for i in range(n)]; v = [100.0] * n
    c[80] = c[79] * 1.10; v[80] = 400.0            # up news day
    c[100] = c[99] * 0.90; v[100] = 400.0          # down news day
    return {"c": c, "v": v}

def test_news_days_need_both_volume_and_a_big_move():
    A = A_of(); ev = N.news_days(A)
    assert ev[80] == 1 and ev[100] == -1
    A["v"][80] = 100.0
    assert 80 not in N.news_days(A)

def test_last_dir_skips_the_last_five_sessions_and_old_events():
    ev = {80: 1, 100: -1}
    assert N.last_dir(ev, 105) == 1                 # day 100 is one of the 5 sessions before 105
    assert N.last_dir(ev, 106) == -1
    assert N.last_dir(ev, 85) == 0 and N.last_dir(ev, 170) == 0
