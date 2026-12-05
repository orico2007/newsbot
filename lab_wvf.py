"""Lab run 149 (2026-12-05): Williams VIX Fix, a synthetic per-stock "fear spike" (web idea).
Sources: https://github.com/czarcrab/tv-indicators-strategies/blob/master/CM_Williams_Vix_Fix.tv (formula and defaults) and
https://in.tradingview.com/script/wYbPyvTV-Williams-Vix-Fix-Bottoms-and-Tops/ (no backtest claims there).
WVF = (highest close 22 - low) / highest close 22 x 100; "spike" = WVF >= SMA20 + 2 stdev(20) or >= 0.85 x highest WVF of 50.
Rules, fixed before the first run: long only at the close. P (primary): spike day, close > SMA200, SPY > 200d, exit close > prior
high, max 7 days, 4 ATR stop, rank by WVF / upper band, 10% x 12, 4/day. Entries/exits through 2025; 2026 sealed. Backtest only."""
import random, statistics

END = "2025-12-31"
PD, BBL, MULT, LB, PH = 22, 20, 2.0, 50, 0.85

def wvf_series(c, l, pd=PD):
    out = [None] * len(c)
    for i in range(pd - 1, len(c)):
        hi = max(c[i - pd + 1:i + 1]); out[i] = (hi - l[i]) / hi * 100
    return out

def spikes(w, bbl=BBL, mult=MULT, lb=LB, ph=PH):
    """per index: None (not enough history) or (spike?, WVF / upper band). Uses values up to the index only."""
    out = [None] * len(w)
    for i in range(len(w)):
        a = w[max(0, i - lb + 1):i + 1]
        if len(a) < lb or any(x is None for x in a): continue
        b = a[-bbl:]; upper = statistics.fmean(b) + mult * statistics.pstdev(b)
        out[i] = (w[i] >= upper or w[i] >= ph * max(a), w[i] / upper if upper > 0 else 0.0)
    return out

def spike_end(S, i):
    """first non-spike day after a spike day."""
    return bool(i > 0 and S[i] and S[i - 1] and S[i - 1][0] and not S[i][0])

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    from sweep import sim
    from lab_52wh import row
    from lab_stmom import NON_STOCKS
    from lab_smallacct import simulate, stats
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); PT.gate_ok = challenger.gate2
    stocks = sorted(s for s in AS if s not in NON_STOCKS)
    PORT = challenger.DEF_PORT
    S = {s: spikes(wvf_series(AS[s]["c"], AS[s]["l"])) for s in stocks}
    spy = sweep.build(raw["SPY"]); SS = spikes(wvf_series(spy["c"], spy["l"]))
    spy_spike = {d: x[0] for d, x in zip(spy["t"], SS) if x}
    gate = {}
    ok = lambda d: gate.setdefault(d, PT.gate_ok(ctx, d, "long", "spy200"))
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}

    def book(cond, hold=7, exit_="prevhl", stop=4.0, gated=True, score=None, spiked=S):
        out = []
        for s in stocks:
            A = AS[s]
            for i in range(200, len(A["t"]) - 1):
                d = A["t"][i]
                if d > END or not spiked[s][i] or (gated and not ok(d)) or not cond(s, A, i): continue
                if exit_ == "none" and i + hold >= len(A["t"]): continue
                r = sim(A, i, "long", stop, exit_, hold)
                if r and r["te"][:10] <= END:
                    out.append(dict(r, sym=s, i=i, t_exit=r["te"], side="long", rule="wvf", score=score(s, i) if score else spiked[s][i][1]))
        return out

    up = lambda s, A, i: A["s200"][i] and A["c"][i] > A["s200"][i]
    P = lambda s, A, i: up(s, A, i) and S[s][i][0]
    V = {"P  spike day, >SMA200 (primary)": dict(cond=P),
         "V1 first day after the spike": dict(cond=lambda s, A, i: up(s, A, i) and spike_end(S[s], i)),
         "V2 P, hold 20, time exit only": dict(cond=P, hold=20, exit_="none"),
         "V3 P, close>SMA50>SMA200": dict(cond=lambda s, A, i: P(s, A, i) and A["c"][i] > A["s50"][i] > A["s200"][i]),
         "V4 P, vol60>=1.75% stocks": dict(cond=lambda s, A, i: P(s, A, i) and (challenger.vol60(A, i) or 0) >= 1.75),
         "V5 SPY in spike: buy >SMA200 stocks": dict(cond=lambda s, A, i: up(s, A, i) and spy_spike.get(A["t"][i], False))}

    def show(name, T, port=PORT):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T): print(f"{name:42} n={len(T)} too few trades: not reported"); return
        R = row(name, T, port, "2025-01-01")
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, port, "2025-01-01")
        print(f"      all signals n={len(T)} avg {statistics.fmean(t['pnl_pct'] for t in T):+.2f}%")
        return R

    live = [t for t in challenger.live_like(AS, ctx) if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    print("stocks", len(stocks))
    print("\n-- A. sleeves (L12 = 2025)")
    show("CHAMPION (live tilt)", live)
    books = {n: book(**a) for n, a in V.items()}
    for n, T in books.items(): show(n, T)

    # controls: same days and counts as P, random stocks above SMA200, same exit
    T0 = books["P  spike day, >SMA200 (primary)"]; count = {}
    for t in T0: count[t["t"]] = count.get(t["t"], 0) + 1
    pool, cache = {}, {}
    for s in stocks:
        for i in range(200, len(AS[s]["t"]) - 1):
            if AS[s]["t"][i] in count and up(s, AS[s], i): pool.setdefault(AS[s]["t"][i], []).append((s, i))
    def rand(seed):
        rng = random.Random(seed); out = []
        for d, n in sorted(count.items()):
            for s, i in rng.sample(pool[d], min(n, len(pool[d]))):
                if (s, i) not in cache: cache[(s, i)] = sim(AS[s], i, "long", 4.0, "prevhl", 7)
                r = cache[(s, i)]
                if r and r["te"][:10] <= END: out.append(dict(r, sym=s, t_exit=r["te"], side="long", score=rng.random()))
        return out
    real = lab.portfolio(T0, **PORT)
    res = [lab.portfolio(rand(n), **PORT) for n in range(300)]
    print(f"  placebo 300 random books (same days/counts, >SMA200): P PF {real['pf_pct']} beats {sum(real['pf_pct'] > r['pf_pct'] for r in res) / 3:.0f}% (median {statistics.median(r['pf_pct'] for r in res):.2f}), "
          f"return {real['ret_pct']} beats {sum(real['ret_pct'] > r['ret_pct'] for r in res) / 3:.0f}% (median {statistics.median(r['ret_pct'] for r in res):.1f})")

    held = {(t["sym"], t["t"]) for t in live}
    for n in ("P  spike day, >SMA200 (primary)", "V4 P, vol60>=1.75% stocks"):
        T = books[n]
        print(f"  champion signals that are also in {n[:2]}: {sum((t['sym'], t['t']) in {(x['sym'], x['t']) for x in T} for t in live)}/{len(live)}")
        show("   " + n[:2] + " without champion's same-day names", [t for t in T if (t["sym"], t["t"]) not in held])
        show("CHAMPION + " + n[:2] + " (shared 12 slots)", live + T)

    cal = spy["t"]; start = min(t["t"] for t in T0)
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if start <= d <= END]
    def mtm(name, T):
        r = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
        s = stats(r, "2025-01-01")
        print(f"  {name:22} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in r["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("  dollar simulator, daily mark-to-market")
    a = mtm("CHAMPION", live); b = mtm("P alone", T0); mtm("CHAMPION + P", live + T0)
    sc = dict(zip(cal, spy["c"])); me = {}
    for d in days: me[d[:7]] = sc[d]
    sv = [sc[days[0]]] + [me[m] for m in sorted(me)]
    print(f"  monthly corr: champion~P {statistics.correlation(a, b):.2f} | P~SPY {statistics.correlation(b, [y / x - 1 for x, y in zip(sv, sv[1:])]):.2f}")

    print("\n-- B. conditioner on champion signals (flat size)")
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t_exit"][:10] <= END and t["sym"] in set(stocks)]
    base = [t for t in flat if IX[t["sym"]].get(t["t"]) is not None and S[t["sym"]][IX[t["sym"]][t["t"]]]]
    g = lambda t: S[t["sym"]][IX[t["sym"]][t["t"]]]
    show("all champion signals", base)
    real_all = lab.portfolio(base, **PORT)
    for nm, f in (("stock in spike", lambda t: g(t)[0]), ("stock NOT in spike", lambda t: not g(t)[0]),
                  ("SPY in spike", lambda t: spy_spike.get(t["t"], False)), ("SPY NOT in spike", lambda t: not spy_spike.get(t["t"], False))):
        Q = [t for t in base if f(t)]
        R = show(nm, Q)
        if R and 0 < len(Q) < len(base):
            res = [lab.portfolio(random.Random(n).sample(base, len(Q)), **PORT) for n in range(500)]
            print(f"      vs 500 random thinnings: PF beats {sum(R['pf_pct'] > r['pf_pct'] for r in res) / 5:.0f}%, return beats {sum(R['ret_pct'] > r['ret_pct'] for r in res) / 5:.0f}%")

if __name__ == "__main__":
    main()

def followup():
    """Added after section B (so NOT pre-registered): SPY spike as an extra size flag on the live tilt, neighbours, overlap."""
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); PT.gate_ok = challenger.gate2
    spy = sweep.build(raw["SPY"]); PORT = challenger.DEF_PORT
    keep = lambda T: [t for t in T if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    live, flat = keep(challenger.live_like(AS, ctx)), keep(challenger.live_like(AS, ctx, tilt=False))
    mult = {(t["sym"], t["t"]): (t["pnl_pct"] / f["pnl_pct"] if f["pnl_pct"] else 1.0) for t, f in zip(live, flat)}
    def flags(**kw):
        return {d: x[0] for d, x in zip(spy["t"], spikes(wvf_series(spy["c"], spy["l"], kw.pop("pd", PD)), **kw)) if x}
    def tilt(F, hi=1.25, lo=0.75, clip=(0.5, 1.5), m_of=None):
        out = []
        for t, f in zip(live, flat):
            m = mult[(t["sym"], t["t"])] * (m_of(t) if m_of else (hi if F.get(t["t"], False) else lo))
            m = min(clip[1], max(clip[0], m)) if clip else m
            out.append(dict(f, pnl_pct=f["pnl_pct"] * m, R=f["R"] * m, w=m))
        return out
    def line(name, T):
        P = lab.portfolio(T, **PORT); tt = P["trades"]
        pf = lambda a, b: FA.span(tt, a, b)
        import research
        ys = " ".join(f"{y}:{research.stat(pf(y, y))['pf_pct']}" for y in ("2021", "2022", "2023", "2024", "2025") if pf(y, y))
        w = statistics.fmean(t.get("w", mult.get((t["sym"], t["t"]), 1.0)) for t in tt)
        print(f"  {name:34} n={P['n']} PF={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']} sh={P['sharpe']} avg-size={w:.3f} ret/size={P['ret_pct'] / w:.1f} "
              f"21-23={research.stat(pf('2021', '2023'))['pf_pct']} 24-25={research.stat(pf('2024', '2025'))['pf_pct']} | {ys}")
        return P
    F = flags()
    print("-- C. size tilt on top of the live tilt")
    line("CHAMPION (live tilt)", live)
    P = line("+ SPY spike 1.25/0.75, clip .5-1.5", tilt(F))
    line("+ same, no clip", tilt(F, clip=None))
    line("+ same, 1.15/0.85", tilt(F, 1.15, 0.85))
    for nm, kw in (("pd 15", dict(pd=15)), ("pd 30", dict(pd=30)), ("mult 1.5", dict(mult=1.5)), ("mult 2.5", dict(mult=2.5)),
                   ("ph 0.75", dict(ph=0.75)), ("ph 0.95", dict(ph=0.95)), ("band only", dict(ph=9)), ("range only", dict(mult=99))):
        G = flags(**kw); line(f"   neighbour {nm}", tilt(G))
    # placebo: same multipliers, shuffled across entry days
    days = sorted({t["t"] for t in live}); on = sum(F.get(d, False) for d in days); res = []
    for n in range(1000):
        G = dict.fromkeys(random.Random(n).sample(days, on), True); res.append(lab.portfolio(tilt(G), **PORT))
    print(f"  placebo 1000 day shuffles ({on}/{len(days)} entry days flagged): PF beats {sum(P['pf_pct'] > r['pf_pct'] for r in res) / 10:.1f}%, "
          f"return beats {sum(P['ret_pct'] > r['ret_pct'] for r in res) / 10:.1f}%")
    # overlap with the existing live flags and with a plain SPY drawdown flag (runs 62-63)
    on_t = [t for t in live if F.get(t["t"], False)]; off_t = [t for t in live if not F.get(t["t"], False)]
    avg = lambda T: statistics.fmean(mult[(t["sym"], t["t"])] for t in T)
    dd = {spy["t"][i]: spy["c"][i] / max(spy["c"][i - 19:i + 1]) - 1 <= -0.02 for i in range(19, len(spy["t"]))}
    ib = challenger.spy_ibs()
    print(f"  all signals: live multiplier on spike days {avg(on_t):.2f} (n {len(on_t)}) vs other {avg(off_t):.2f} (n {len(off_t)}); "
          f"SPY 20d drawdown<=-2% on {100 * statistics.fmean(bool(dd.get(t['t'])) for t in on_t):.0f}% vs {100 * statistics.fmean(bool(dd.get(t['t'])) for t in off_t):.0f}%; "
          f"SPY IBS<0.3 on {100 * statistics.fmean(ib[t['t']] < .3 for t in on_t):.0f}% vs {100 * statistics.fmean(ib[t['t']] < .3 for t in off_t):.0f}%")
    line("+ plain SPY dd<=-2% flag (control)", tilt(dd))
