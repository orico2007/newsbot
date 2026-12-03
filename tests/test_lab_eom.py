import datetime
import lab_eom as E

def _cal(n=200):
    d, out = datetime.date(2022, 1, 3), []
    while len(out) < n:
        if d.weekday() < 5: out.append(d.isoformat())
        d += datetime.timedelta(days=1)
    return out

def test_fourth_friday():
    assert E.fourth_friday("2022-01") == "2022-01-28"
    assert E.fourth_friday("2022-07") == "2022-07-22"

def test_window_runs_from_fourth_friday_to_month_end():
    cal = _cal(); W = E.month_windows(cal)
    a, b, e = W["2022-01"]
    assert (cal[a], cal[b], cal[e]) == ("2022-01-28", "2022-01-31", "2022-01-31")
    a2, b2, e2 = E.month_windows(cal, shift=5)["2022-01"]
    assert (a2, b2, e2) == (a - 5, b - 5, e)
    assert cal[-1][:7] not in W  # the open month is excluded

def test_holding_uses_only_known_signal_and_seals_2026():
    cal = _cal(1100); H = E.holding(cal, E.month_windows(cal))
    assert all(a <= b <= e < x for _, e, x, a, b in H)
    assert max(cal[x] for _, _, x, _, _ in H) < "2026"

def test_long_rule_is_cash_after_positive_signal():
    rows = [("2022-01", 1.0, 5.0), ("2022-02", -1.0, 3.0)]
    assert E.book(rows, "long", cost=0) == [0, 3.0]
    assert E.book(rows, "ls", cost=0) == [-5.0, 3.0]
