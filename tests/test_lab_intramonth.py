import lab_intramonth as m

def _data(n=420):
    import datetime
    d0 = datetime.date(2024, 1, 1); dates = []
    while len(dates) < n:
        if d0.weekday() < 5: dates.append(d0.isoformat())
        d0 += datetime.timedelta(days=1)
    C = {s: [100 * (1 + 0.0001 * k) ** t for t in range(n)] for k, s in enumerate(m.SECT + ["SPY"])}
    return dates, C

def test_month_end_excludes_open_month():
    dates = ["2026-01-29", "2026-01-30", "2026-02-02", "2026-02-27", "2026-03-02"]
    assert m.month_ends(dates) == [1, 3]

def test_windows_offsets_and_no_lookahead_ranking():
    dates, C = _data(); me = m.month_ends(dates)
    for leg, (a, b, back, _) in m.LEGS.items():
        for w in m.windows(dates, C, leg):
            D = w["i"] - a
            assert D in me and w["j"] == D + b
            r = me[me.index(D) - back]
            assert r <= w["i"] and w["top"] == m.rank(C, r)[:3]
            changed = {s: v[:r + 1] + [1.0] * (len(v) - r - 1) for s, v in C.items()}
            assert m.rank(changed, r) == m.rank(C, r)

def test_books_and_equity_match_window_return():
    dates, C = _data(); w = m.windows(dates, C, "REV")[0]
    assert m.book(w, "long") == (w["bot"], [])
    assert m.book(w, "ls") == (w["bot"], w["top"])
    for mode in ("long", "ls"):
        eq, _ = m.equity(dates, C, [w], mode)
        assert abs((eq[-1] - 1) * 100 - m.window_pnl(C, w, mode, 0.0)) < 1e-9
