import random
import lab, market
import lab_slots as S

def T(sym, d, x, score=0, pnl=1.0): return dict(sym=sym, t=d, t_exit=x, score=score, pnl_pct=pnl, R=pnl, side="long")

def _same_sector(n):
    sec = next(s for s in set(market.SECTOR_OF.values()) if sum(v == s for v in market.SECTOR_OF.values()) >= n)
    return [k for k, v in market.SECTOR_OF.items() if v == sec][:n]

def test_take_matches_lab_portfolio_without_other_positions():
    trades = [T(f"Z{i}", f"2021-01-{4 + i % 5:02d}", f"2021-01-{12 + i % 7:02d}", score=i) for i in range(40)]
    a = S.take(trades)[0]; b = lab.portfolio(trades, max_pos=12, per_day=4, size_pct=10)["trades"]
    assert sorted((t["sym"], t["t"]) for t in a) == sorted((t["sym"], t["t"]) for t in b)

def test_other_positions_use_slots_sector_room_and_symbols():
    a, b, c = _same_sector(3); d = "2021-01-04"
    trades = [T(c, d, "2021-01-08", 2), T("ZZZ", d, "2021-01-08", 1)]
    assert len(S.take(trades)[0]) == 2
    assert [t["sym"] for t in S.take(trades, books={d: (a, b)})[0]] == ["ZZZ"]              # sector full
    assert len(S.take(trades, books={d: (a, b)}, other_in_sector=False)[0]) == 2            # separate sector count
    assert [t["sym"] for t in S.take(trades, books={d: (c,)}, other_in_sector=False)[0]] == ["ZZZ"]   # already held
    assert [t["sym"] for t in S.take(trades, max_pos=3, books={d: ("Q1", "Q2")})[0]] == [c]  # one slot left
    assert S.take(trades, max_pos=2, books={d: ("Q1", "Q2")})[0] == []

def test_random_books_size_cap_and_turnover():
    pool = sorted(market.SECTOR_OF)[:40]; days = [f"d{i:03d}" for i in range(200)]
    B = S.random_books(days, pool, 6, random.Random(1), life=5)
    for d in days:
        assert len(B[d]) <= 6 and len(set(B[d])) == len(B[d])
        for sec in {market.SECTOR_OF[s] for s in B[d]}:
            assert sum(market.SECTOR_OF[s] == sec for s in B[d]) <= 2
    assert len({B[d] for d in days}) > 20
    assert all(v == () for v in S.random_books(days, pool, 0, random.Random(1)).values())
