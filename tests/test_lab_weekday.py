import datetime
import lab_weekday as W

def _series(n=300):
    d, out = datetime.date(2022, 1, 3), []
    while len(out) < n:
        if d.weekday() < 5: out.append(d.isoformat())
        d += datetime.timedelta(days=1)
    c = [100.0]
    for x in out[1:]: c.append(c[-1] * (1.01 if W.weekday(x) == 0 else 1.0))  # only Mondays rise
    return out, c

def test_same_weekday_score_and_control():
    t, c = _series()
    same, other = W.swm_scores(t, c), W.swm_scores(t, c, same=False)
    assert abs(same(299, 0) - 0.01) < 1e-9 and abs(same(299, 1)) < 1e-12
    assert other(299, 0) == 0 and other(299, 1) > 0
    assert same(100, 0) is None  # not enough history

def test_score_ignores_skipped_and_later_returns():
    t, c = _series()
    before = W.swm_scores(t, c)(270, 0)
    c2 = c[:250] + [x * (2 + k % 3) for k, x in enumerate(c[250:])]  # change everything after day 270-21
    assert W.swm_scores(t, c2)(270, 0) == before
