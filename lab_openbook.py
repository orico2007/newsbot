"""Lab run 191 (2026-12-11): THE OPEN BOOK'S UNREALIZED P&L (own idea). When the champion's already-open positions are
under water, should it still add new dips (skip / resize)? Runs 21 and 44 used CLOSED trades, run 181 the whole universe's
pullbacks; neither marked the strategy's own open positions. Backtest only.
`python3 lab_openbook.py` uses 2021-25 only; `python3 lab_openbook.py 2026` is the one-time look at the frozen primary."""
import random, statistics, sys
from collections import defaultdict

PRIMARY = -2.0   # skip new entries while the open book's mean unrealized return is <= this % (fixed before the first run)

def book_value(open_pos, d, close):
    """mean unrealized % of the open positions at the close of day d; None when nothing is open. close(sym, date) -> price."""
    v = [(close(p["sym"], d) / close(p["sym"], p["t"]) - 1) * 100 for p in open_pos]
    return sum(v) / len(v) if v else None

def walk(trades, close, keep, sector_of, max_pos=12, per_day=4, sector_cap=2):
    """lab.portfolio's selection, day by day, with a rule that sees the book first. keep(book list) -> False blocks the
    day's entries. Returns the taken trades, each with book (mean unrealized %) and nopen. The book is the walk's own."""
    by_day = defaultdict(list)
    for t in trades: by_day[t["t"]].append(t)
    open_pos, taken = [], []
    for d in sorted(by_day):
        open_pos = [p for p in open_pos if p["t_exit"] > d]
        b = book_value(open_pos, d, close); n_open = len(open_pos)
        vals = [(close(p["sym"], d) / close(p["sym"], p["t"]) - 1) for p in open_pos]
        info = dict(book=b, nopen=n_open, allred=bool(vals) and max(vals) < 0)
        if not keep(info): continue
        slots = max_pos - n_open; held = {p["sym"] for p in open_pos}; secs = defaultdict(int)
        for p in open_pos: secs[sector_of(p["sym"])] += 1
        n = 0
        for t in sorted(by_day[d], key=lambda x: -x.get("score", 0)):
            if n >= per_day or n >= slots: break
            sec = sector_of(t["sym"])
            if t["sym"] in held or (sec and sector_cap and secs[sec] >= sector_cap): continue
            u = dict(t, **info); open_pos.append(u); taken.append(u); held.add(t["sym"]); secs[sec] += 1; n += 1
    return taken

def main():
    import sweep, challenger, market
    import portfolio_test as PT
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_52wh import row
    from lab_dipthermo import clip_tilt
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    close = lambda s, d: AS[s]["c"][IX[s][d]] if d in IX[s] else AS[s]["c"][max(i for x, i in IX[s].items() if x <= d)]
    flat = FA.build(AS, FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)))
    ALL = [dict(t, _flat=f["pnl_pct"]) for t, f in zip(challenger.stack3cap(flat), flat)]
    run = lambda T, keep: walk(T, close, keep, market.SECTOR_OF.get)
    below = lambda x: (lambda b: b["book"] is None or b["book"] > x)
    year = sys.argv[1:] == ["2026"]
    T = [t for t in ALL if (t["t"][:4] == "2026") == year]
    champ = run(T, lambda b: True)
    if year:
        row("2026 champion", champ, kw, "2026-01-01")
        row("2026 primary: skip book<=-2", run(T, below(PRIMARY)), kw, "2026-01-01")
        v = [t["_flat"] for t in champ if t["book"] is not None and t["book"] <= PRIMARY]
        print("2026 entries into a red book:", len(v), "avg", round(statistics.mean(v), 2) if v else None)
        return
    cut = "2025-01-01"
    def show(name, X):
        row(name, X, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            if FA.span(X, a, b): row("   " + lbl, FA.span(X, a, b), kw, cut)
    show("champion", champ)
    print("check vs lab.portfolio:", FA.port(T)["n"], len(champ), FA.port(T)["pf_pct"])
    print("\n== flat avg per taken trade by book state at entry")
    for nm, f in (("empty", lambda b: b is None), ("<=-4", lambda b: b is not None and b <= -4),
                  ("-4..-2", lambda b: b is not None and -4 < b <= -2), ("-2..0", lambda b: b is not None and -2 < b <= 0),
                  (">0", lambda b: b is not None and b > 0)):
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            v = [t for t in FA.span(champ, a, b) if f(t["book"])]
            if v: print(f"  {nm:7} {lbl}: n={len(v):3} days={len({t['t'] for t in v}):2} avg={statistics.mean(t['_flat'] for t in v):+.2f} "
                        f"win={100 * sum(t['_flat'] > 0 for t in v) / len(v):.0f}")
    print("\n== skip rules (own book, path dependent)")
    for x in (0.0, -1.0, -2.0, -4.0):
        show(f"skip book<={x}" + (" PRIMARY" if x == PRIMARY else ""), run(T, below(x)))
    show("skip when every open position is red", run(T, lambda b: not b["allred"]))
    show("control: only empty book or red<=-2", run(T, lambda b: b["book"] is None or b["book"] <= PRIMARY))
    show("control: only into an empty book", run(T, lambda b: b["nopen"] == 0))
    print("\n== size tilts on the champion's own entries")
    red = lambda t: t["book"] is not None and t["book"] <= PRIMARY
    for nm, on in (("tilt: smaller into red book", lambda t: not red(t)), ("tilt: bigger into red book", red)):
        show(nm, [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], None if t["book"] is None else on(t))) for t in champ])
    keep = run(T, below(PRIMARY))
    print("\n== placebo for the primary: random whole-day removals of the same size")
    print("removed:", len(champ) - len(keep), FA.placebo(keep, champ, True))

if __name__ == "__main__":
    main()
