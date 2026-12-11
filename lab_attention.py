"""Lab run 190 (2026-12-11): DAILY WINNERS AND LOSERS / attention rankings (web idea; Kumar, Ruenzi & Ungeheuer).
Source (summary fetched, claims unverified): https://www.cxoadvisory.com/technical-trading/short-the-biggest-daily-movers/
(each day the 80 best and 80 worst US stocks; stocks on BOTH lists in the prior month underperform stocks on NEITHER by
about 1.6%/month, 1963-2015, gross). Here the lists are drawn inside the cached single stocks (top / bottom 5% each day),
so this is a small-universe proxy, not a replication. Backtest only; 2026 sealed (dropped).
`python3 lab_attention.py`"""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT

SHARE, LOOK = 0.05, 21

def day_lists(rets, share=SHARE, least=3):
    """rets: {symbol: day return}. -> (winners, losers): the top and bottom `share` of the symbols, at least `least` each."""
    k = max(least, round(len(rets) * share))
    if len(rets) < 2 * k: return set(), set()
    order = sorted(rets, key=lambda s: (rets[s], s))
    return set(order[-k:]), set(order[:k])

def lists_by_date(AS, skip, share=SHARE):
    R = {}
    for s, A in AS.items():
        if s in skip: continue
        t, c = A["t"], A["c"]
        for i in range(1, len(c)): R.setdefault(t[i], {})[s] = c[i] / c[i - 1] - 1
    return {d: day_lists(r, share) for d, r in R.items()}

def counts(L, dates, i, sym, n=LOOK):
    """(winner days, loser days) of sym over the n sessions dates[i-n+1 .. i]; None without a full window."""
    if i - n + 1 < 1: return None
    w = l = 0
    for d in dates[i - n + 1:i + 1]:
        win, lose = L.get(d, (set(), set()))
        w += sym in win; l += sym in lose
    return w, l

def group(wl):
    w, l = wl
    return "both" if w and l else "winner" if w else "loser" if l else "never"

def main(share=SHARE, full=True):
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_52wh import row
    from lab_dipthermo import clip_tilt
    from lab_stmom import month_ends, NON_STOCKS, tstat, SLEEVE_PORT
    from sweep import sim
    AS, ctx = sweep.load_all(); bars = lab.load_bars()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    L = lists_by_date(AS, NON_STOCKS, share)
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
    flat = sealed(FA.build(AS, raw)); T = challenger.stack3cap(flat)
    out = []
    for t, f in zip(T, flat):
        s = t["sym"]; i = IX[s][t["t"]]; wl = counts(L, AS[s]["t"], i - 1, s)  # window ends the day BEFORE the signal
        out.append(dict(t, _flat=f["pnl_pct"], g=None if wl is None or s in NON_STOCKS else group(wl),
                        att=None if wl is None or s in NON_STOCKS else sum(wl), today=s in L.get(t["t"], (set(), set()))[1],
                        vol=challenger.vol60(AS[s], i)))
    T = out
    print(f"share {share}: data to {bars['SPY'][-1]['t'][:10]} signals 2021-25: {len(T)} without a group: {sum(t['g'] is None for t in T)}")
    early = lambda X: [t for t in X if t["t"][:4] <= "2023"]; late = lambda X: [t for t in X if t["t"][:4] >= "2024"]
    def show(name, X):
        f = row(name, X, kw, cut); e = row("   2021-23", early(X), kw, cut); row("   2024-25", late(X), kw, cut)
        return f, e
    show("CHAMPION (tilted)", T)
    print("\n== flat avg per signal by group (window ends the day before)")
    for g in ("never", "winner", "loser", "both"):
        for lbl, fn in (("2021-23", early), ("2024-25", late)):
            v = [t for t in fn(T) if t["g"] == g]
            if v: print(f"  {g:7} {lbl}: n={len(v):3} avg={statistics.mean(t['_flat'] for t in v):+.2f} "
                        f"win={100 * sum(t['_flat'] > 0 for t in v) / len(v):.0f} vol60={statistics.mean(t['vol'] for t in v):.2f}")
    cuts = sorted(t["att"] for t in early(T) if t["att"] is not None); hi = cuts[2 * len(cuts) // 3]
    print("attention-count top-third cut from 2021-23:", hi)
    KEEP = {"skip BOTH (PRIMARY)": lambda t: t["g"] != "both",
            "skip high attention count": lambda t: t["att"] is None or t["att"] <= hi,
            "only NEVER": lambda t: t["g"] == "never",
            "skip winner-only": lambda t: t["g"] != "winner",
            "skip loser-only": lambda t: t["g"] != "loser",
            "skip if on today's loser list": lambda t: not t["today"],
            "control: ONLY today's losers": lambda t: t["today"],
            "control: ONLY both": lambda t: t["g"] == "both"}
    E = {}
    for nm, keep in KEEP.items():
        _, e = show(nm, [t for t in T if keep(t)])
        if not nm.startswith("control"): E[nm] = e["pf_pct"]
    pick = max(E, key=E.get); print("EARLY PICK:", pick, E)
    def tilt(keep): return [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], keep(t))) for t in T]
    show("TILT primary 1.25/0.75, clipped", tilt(KEEP["skip BOTH (PRIMARY)"]))
    show("TILT on early pick", tilt(KEEP[pick]))
    for nm in {"skip BOTH (PRIMARY)", pick}:
        print("placebo (whole days)", nm, FA.placebo([t for t in T if KEEP[nm](t)], T, True))
    for nm, sg in (("rank fewest list days first", -1), ("rank most list days first", 1)):
        show(nm, [dict(t, score=sg * (t["att"] or 0)) for t in T])
    if not full: return

    print("\n== monthly sleeves: group from the month's lists, month end to next month end, 4 ATR stop, SPY>200d")
    ends = [d for d in month_ends(sweep.build(bars["SPY"])["t"]) if "2020-12" <= d[:7] <= "2025-12"]
    rng = random.Random(190); P = {}
    for d, nx in zip(ends, ends[1:]):
        if not PT.gate_ok(ctx, d, "long", "spy200"): continue
        c = []
        for s, A in AS.items():
            if s in NON_STOCKS: continue
            i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < 252: continue
            wl = counts(L, A["t"], i, s); r = sim(A, i, "long", 4.0, "none", k - i)
            if wl is None or not r: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="att", g=group(wl), vol=challenger.vol60(A, i), score=rng.random())
            c.append(r)
        if c:
            v = sorted(x["vol"] for x in c); q = (v[len(v) // 3], v[2 * len(v) // 3])
            for x in c: x["vt"] = sum(x["vol"] > y for y in q)
            P[d] = c
    S = {}
    for g in ("never", "both", "winner", "loser"):
        X = [t for c in P.values() for t in c if t["g"] == g]; S[g] = X
        row(f"sleeve {g}", X, SLEEVE_PORT, cut)
        ex, vn = {}, {}
        for d, c in P.items():
            m = [t for t in c if t["g"] == g]
            if not m: continue
            ex[d] = statistics.mean(t["pnl_pct"] for t in m) - statistics.mean(t["pnl_pct"] for t in c)
            base = {k: statistics.mean(t["pnl_pct"] for t in c if t["vt"] == k) for k in {t["vt"] for t in c}}
            vn[d] = statistics.mean(t["pnl_pct"] - base[t["vt"]] for t in m)
        for lbl, e in (("vs equal-weight", ex), ("vs same-vol third", vn)):
            f = lambda a, b: [x for d, x in e.items() if a <= d[:4] <= b]
            print(f"   {lbl} %/month (t):", {s: (round(statistics.mean(f(a, b)), 2), round(tstat(f(a, b)), 2))
                  for s, a, b in (("all", "2020", "2025"), ("early", "2020", "2023"), ("late", "2024", "2025"))})
        print("   avg names per month:", round(statistics.mean(sum(t["g"] == g for t in c) for c in P.values()), 1))
    show("champion + NEVER sleeve (shared slots)", [dict(t) for t in T] + [dict(t, score=-1e9 + t["score"]) for t in S["never"]])
    def monthly(X, k):
        m = {}
        for t in lab.portfolio(X, **k)["trades"]: m[t["t_exit"][:7]] = m.get(t["t_exit"][:7], 0) + t["pnl_pct"]
        return m
    a = monthly(T, kw); b = monthly(S["never"], SLEEVE_PORT)
    months = sorted({d[:7] for d in sweep.build(bars["SPY"])["t"] if "2021" <= d[:4] <= "2025"})
    print("monthly corr with champion:", round(statistics.correlation([a.get(m, 0) for m in months], [b.get(m, 0) for m in months]), 2))

if __name__ == "__main__":
    main()
    print("\n######## robustness: 2% lists (paper-like tail)"); main(0.02, full=False)
