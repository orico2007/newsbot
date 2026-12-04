import datetime
import lab_distdays as L

def bars(closes, vols=None):
    d0 = datetime.date(2022, 1, 1)
    return [{"t": (d0 + datetime.timedelta(days=i)).isoformat(), "o": c, "h": c, "l": c, "c": c,
             "v": (vols[i] if vols else 100)} for i, c in enumerate(closes)]

def test_distribution_day_needs_drop_and_higher_volume():
    b = bars([100, 99, 98, 97.9], [100, 200, 150, 300])   # day1 counts; day2 lower volume; day3 drop too small
    assert list(L.dist_count(b).values()) == [1, 1, 1]

def test_distribution_day_expires_by_age_and_by_rally():
    b = bars([100, 99] + [99] * 30, [100, 200] + [100] * 30)
    c = list(L.dist_count(b).values())
    assert c[24] == 1 and c[25] == 0
    b = bars([100, 99, 104], [100, 200, 100])             # close 5% above the distribution day's close
    assert list(L.dist_count(b).values()) == [1, 0]

def test_count_uses_no_later_bars():
    b = bars([100, 99, 98, 105], [100, 200, 300, 100])
    full, part = L.dist_count(b), L.dist_count(b[:3])
    assert all(full[d] == v for d, v in part.items())

def test_follow_through_ends_correction_and_undercut_restarts_it():
    closes = [100, 100, 92, 90, 91, 91.5, 92, 94, 89]
    vols = [100, 100, 100, 100, 100, 100, 100, 200, 100]
    s = list(L.ftd_state(bars(closes, vols)).values())
    assert s[2] == "corr" and s[6] == "corr"      # day 3 of the rally: too early
    assert s[7] == "up"                           # day 4: +2% on higher volume
    assert s[8] == "corr"                         # close under the rally low

def test_thrust_detects_fast_washout_to_surge():
    syms = [s for s in L.market.SECTOR_OF][:60]
    path = [100 - i for i in range(30)] + [71 + i for i in range(1, 16)]
    assert len(L.thrusts({s: bars(path) for s in syms})) == 1
    assert L.thrusts({s: bars([100 + i for i in range(40)]) for s in syms}) == []
