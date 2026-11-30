"""Lab run 105 (2026-11-30): SLOT CROWDING. In live, chart-pattern, scan, news and day positions count against the same 12
position slots and the same 2-per-sector cap as the mean-reversion (mr) champion; every backtest gives mr all 12.
What does that cost? Own idea. Backtest only."""
import datetime, random, statistics
from collections import defaultdict
import lab, sweep, challenger, research, market
from rules_loader import load_rules
from lab_smallacct import simulate, pf

def take(trades, days=None, max_pos=12, per_day=4, sector_cap=2, books=None, other_in_sector=True):
    """lab.portfolio's selection rule plus a book of OTHER positions: books[day] = symbols held by other strategies that day.
    They use slots, count toward the sector cap and block their own symbol (bot._gate / risk.evaluate_entry). Returns
    (taken trades, mr positions already open at each entry)."""
    by_day = defaultdict(list)
    for t in trades: by_day[t["t"]].append(t)
    open_pos, taken, depth = [], [], []
    for d in sorted(by_day):
        open_pos = [p for p in open_pos if p["t_exit"] > d]
        other = (books or {}).get(d, ())
        slots = max_pos - len(open_pos) - len(other)
        if slots <= 0: continue
        held = {p["sym"] for p in open_pos} | set(other); secs = defaultdict(int)
        for s in [p["sym"] for p in open_pos] + list(other if other_in_sector else ()): secs[market.SECTOR_OF.get(s)] += 1
        n = 0
        for t in sorted(by_day[d], key=lambda x: -x.get("score", 0)):
            if n >= per_day or n >= slots: break
            if t["sym"] in held: continue
            sec = market.SECTOR_OF.get(t["sym"])
            if sec and sector_cap and secs[sec] >= sector_cap: continue
            depth.append(len(open_pos)); open_pos.append(t); taken.append(t); held.add(t["sym"]); secs[sec] += 1; n += 1
    return taken, depth

def random_books(days, pool, m, rng, life=15, sector_cap=2):
    """m other positions at all times, each replaced after 1..2*life-1 sessions (mean `life`), drawn from `pool`,
    never more than sector_cap per sector (live enforces the cap on them too). Random, so unrelated to mr signal timing."""
    book, out = {}, {}
    for k, d in enumerate(days):
        book = {s: e for s, e in book.items() if e > k}
        order = pool[:]; rng.shuffle(order)
        for s in order:
            if len(book) >= m: break
            sec = market.SECTOR_OF.get(s)
            if s in book or (sec and sum(market.SECTOR_OF.get(x) == sec for x in book) >= sector_cap): continue
            book[s] = k + (rng.randint(1, 2 * life - 1) if k else rng.randint(1, life))
        out[d] = tuple(book)
    return out

def metrics(T, size=10.0, cut=None):
    """realized-only equity in exit order, as lab.portfolio."""
    eq = peak = 100.0; dd = 0.0
    for t in sorted(T, key=lambda t: t["t_exit"]):
        eq *= 1 + size / 100 * t["pnl_pct"] / 100; peak = max(peak, eq); dd = max(dd, (peak - eq) / peak * 100)
    s = research.stat(T)
    out = {"n": len(T), "win": s["win"] if T else 0, "pf": s["pf_pct"] if T else None, "ret": round(eq - 100, 1), "dd": round(dd, 1)}
    if cut:
        x = [t for t in T if t["t"] >= cut]; out["l12n"] = len(x); out["l12"] = research.stat(x)["pf_pct"] if x else None
    return out

def years(T):
    out = []
    for y in ("2021", "2022", "2023", "2024", "2025", "2026"):
        x = [t for t in T if t["t"][:4] == y]; out.append(str(research.stat(x)["pf_pct"]) if x else "-")
    return "/".join(out)

def span(T, a, b): return [t for t in T if a <= t["t"][:4] <= b]

def show(name, T, cut):
    m = metrics(T, cut=cut); e, l = metrics(span(T, "2021", "2023")), metrics(span(T, "2024", "2025"))
    print(f"| {name} | {m['n']} | {m['win']} | {m['pf']} | {m['ret']} | {m['dd']} | {m['l12']} ({m['l12n']}) | {years(T)} | "
          f"{e['pf']}/{e['ret']} | {l['pf']}/{l['ret']} |", flush=True)

def q(xs, p):
    xs = sorted(x for x in xs if x is not None)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else None

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); bars = lab.load_bars()
    cal = [b["t"][:10] for b in bars["SPY"] if b["t"][:10] >= "2021-01-01"]; last = cal[-1]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    flat = challenger.live_like(AS, ctx, tilt=False); tilt = challenger.stack3cap(flat)
    print("data through", last, "signals", len(flat))
    base = take(flat, cal)[0]
    ref = lab.portfolio(flat, **challenger.DEF_PORT)
    key = lambda T: sorted((t["sym"], t["t"]) for t in T)
    assert key(ref["trades"]) == key(base), "take() must match lab.portfolio when there are no other positions"
    head = "| Variant | Trades | Win % | PF | Return % | DD % | L12 PF (n) | PF 2021..2026 | 21-23 PF/ret | 24-25 PF/ret |\n|---|---|---|---|---|---|---|---|---|---|"
    for label, S in (("FLAT size", flat), ("LIVE TILT (PF size-weighted)", tilt)):
        print(f"\n### A. {label}: only k of the 12 slots free for mr (other positions take no sector room)"); print(head)
        for k in (12, 8, 6, 5, 4, 3, 2, 1):
            show(f"k={k}", take(S, cal, max_pos=k)[0], cut)
    print("\n### B. FLAT, value of each slot: trades by number of mr positions already open at entry (k=12)")
    T, depth = take(flat, cal)
    for lo, hi in ((0, 0), (1, 1), (2, 3), (4, 5), (6, 11)):
        X = [t for t, n in zip(T, depth) if lo <= n <= hi]
        if X:
            m = metrics(X); e, l = metrics(span(X, "2021", "2023")), metrics(span(X, "2024", "2025"))
            print(f"open {lo}-{hi}: n={m['n']} win={m['win']} PF={m['pf']} sum%={round(sum(t['pnl_pct'] for t in X), 1)} | 21-23 n={e['n']} PF={e['pf']} | 24-25 n={l['n']} PF={l['pf']}")
    print("most mr positions open at once:", max(depth) + 1)
    rules = load_rules(); pool = [s for s in rules["swing"]["watchlist"]]
    DRAWS = 300
    for life in (15, 8):
        print(f"\n### C. FLAT, random book of m other positions from the 40-stock watchlist, mean life {life} sessions, {DRAWS} draws: median [p10, p90]")
        for sector in (True, False):
            for m in (0, 4, 6, 8, 10, 11):
                if not sector and m not in (6, 8, 10): continue
                rng = random.Random(1000 + m); R = defaultdict(list)
                for _ in range(DRAWS if m else 1):
                    books = random_books(cal, pool, m, rng, life)
                    # sector=False: others use slots and symbols only (what a separate mr sector count would give)
                    X = take(flat, cal, books=books)[0] if sector else take(flat, cal, books=books, other_in_sector=False)[0]
                    for nm, Y in (("all", X), ("e", span(X, "2021", "2023")), ("l", span(X, "2024", "2025"))):
                        z = metrics(Y, cut=cut if nm == "all" else None)
                        for key, v in z.items(): R[nm + key].append(v)
                f = lambda k: f"{q(R[k], .5)} [{q(R[k], .1)}, {q(R[k], .9)}]"
                print(f"m={m:2} sector_shared={sector}: trades {f('alln')} | PF {f('allpf')} | ret {f('allret')} | DD {q(R['alldd'], .5)} | "
                      f"L12 PF {f('alll12')} | 21-23 ret {f('eret')} | 24-25 ret {f('lret')}", flush=True)
    print("\n### D. $100k whole shares, daily mark-to-market, flat 10%: gross room left to mr (90% cap minus what other positions use)")
    closes = {s: {b["t"][:10]: b["c"] for b in v} for s, v in bars.items()}
    px = {(s, A["t"][i]): A["c"][i] for s, A in AS.items() for i in range(len(A["c"]))}
    D = [dict(t, px=px[(t["sym"], t["t"])]) for t in flat]
    for gross in (90, 75, 60, 45, 30):
        r = simulate(D, closes, cal, cash0=100000, size_pct=10, max_pos=12, per_day=4, gross_pct=gross)
        eq = [v for _, v in r["curve"]]; peak = eq[0]; dd = 0
        for v in eq: peak = max(peak, v); dd = max(dd, (peak - v) / peak * 100)
        done = [t for t in r["taken"] if "pnl_usd" in t]
        print(f"gross room {gross}%: trades={len(r['taken'])} PF={pf(done)} ret={round((eq[-1] / 100000 - 1) * 100, 1)} MTM DD={round(dd, 1)} peak mr weight={round(max((t['wt'] for t in r['taken']), default=0) * 100, 1)}%")
    print("\n### F. Median PF by year over 300 random books (watchlist, mean life 15, FLAT)")
    for m, sector in ((0, True), (4, True), (6, True), (8, True), (6, False), (8, False)):
        rng = random.Random(3000 + m); R = defaultdict(list)
        for _ in range(DRAWS if m else 1):
            X = take(flat, cal, books=random_books(cal, pool, m, rng), other_in_sector=sector)[0]
            for y, v in enumerate(years(X).split("/")):
                R[y].append(None if v in ("-", "None") else float(v))
        print(f"m={m} sector_shared={sector}: " + " / ".join(str(q(R[y], .5)) for y in range(6)), flush=True)
    print("\n### E. Robustness of the random book (FLAT, mean life 15, 300 draws): where the other positions come from")
    universe = sorted(AS)
    for name, p, nosec_share in (("40-stock watchlist", pool, 0.0), ("all 126 stocks", universe, 0.0),
                                 ("watchlist, 25% of others outside the universe (no sector)", pool, 0.25)):
        for m in (4, 6, 8):
            for sector in (True, False):
                rng = random.Random(2000 + m); R = defaultdict(list)
                outside = [f"OUT{j}" for j in range(40)]
                mix = p + outside[:round(len(p) * nosec_share / (1 - nosec_share))] if nosec_share else p
                for _ in range(DRAWS):
                    X = take(flat, cal, books=random_books(cal, list(mix), m, rng), other_in_sector=sector)[0]
                    z = metrics(X); R["n"].append(z["n"]); R["pf"].append(z["pf"]); R["ret"].append(z["ret"])
                    R["e"].append(metrics(span(X, "2021", "2023"))["ret"]); R["l"].append(metrics(span(X, "2024", "2025"))["ret"])
                print(f"{name:58} m={m} sector_shared={str(sector):5}: trades {q(R['n'], .5)} | PF {q(R['pf'], .5)} | ret {q(R['ret'], .5)} | 21-23 ret {q(R['e'], .5)} | 24-25 ret {q(R['l'], .5)}", flush=True)
