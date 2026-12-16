import datetime
import lab_oilexp as L

def weekdays(a, n):
    d = datetime.date.fromisoformat(a); out = []
    while len(out) < n:
        if d.weekday() < 5: out.append(d.isoformat())
        d += datetime.timedelta(days=1)
    return out

def test_expiry_dates():
    D = weekdays("2026-09-01", 75)
    got = [D[i] for i in L.expiries(D)]
    # Sep 25 2026 is a Friday -> Sep 22; Oct 25 is a Sunday (last session Oct 23) -> Oct 20
    assert got[:2] == ["2026-09-22", "2026-10-20"]

def test_short_window():
    D = weekdays("2026-09-01", 6); c = [10, 10, 10, 11, 12, 9]
    (d, p), = L.short_trades(D, c, [3])
    assert d == D[2] and abs(p - (-20 - 0.1)) < 1e-9
