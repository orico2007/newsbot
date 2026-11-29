"""Lab run 98 (2026-11-29): sectoral intramonth momentum cycle (web idea: Quantpedia, Dujava 2026, after Nathan/Suominen/Tasa SSRN 6426026).
Nine SPDR sector ETFs ranked by 252-day return at each month-end. D = last session of a month.
  leg PRE : buy top-3 at close D-10, sell at close D-5 (ranking from the previous month-end)
  leg D1  : buy top-3 (new ranking) at close D, sell at close D+1
  leg REV : at close D+1 buy bottom-3, sell at close D+3
Backtest only."""
import datetime, random, statistics
from collections import defaultdict

SECT = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
# leg -> (entry offset from D, exit offset from D, ranking month-end lag, side taken by the long book)
LEGS = {"PRE": (-10, -5, 1, "top"), "D1": (0, 1, 0, "top"), "REV": (1, 3, 0, "bot")}

def month_ends(dates):
    """index of the last session of every COMPLETED month (the final, still open month is excluded)."""
    return [i for i in range(len(dates) - 1) if dates[i][:7] != dates[i + 1][:7]]

def align(bars, syms=SECT):
    """closes of all symbols on the dates every one of them (and SPY) has."""
    maps = {s: {b["t"][:10]: b["c"] for b in bars[s]} for s in list(syms) + ["SPY"]}
    dates = sorted(set.intersection(*(set(m) for m in maps.values())))
    return dates, {s: [m[d] for d in dates] for s, m in maps.items()}

def rank(C, i, syms=SECT, lb=252):
    """best first, by close[i]/close[i-lb]; uses nothing after i."""
    return sorted(syms, key=lambda s: C[s][i] / C[s][i - lb], reverse=True)

def windows(dates, C, leg, shift=0, lag_rank=0, lb=252, topn=3):
    """one dict per calendar window: entry idx, exit idx, top and bottom baskets. shift moves the whole calendar."""
    a, b, back, _ = LEGS[leg]; me = month_ends(dates); out = []
    for k in range(back, len(me)):
        D = me[k]; r = me[k - back] - lag_rank
        i, j = D + a + shift, D + b + shift
        if r < lb or i < r or i < 0 or j >= len(dates): continue
        o = rank(C, r, lb=lb)
        out.append(dict(leg=leg, i=i, j=j, top=o[:topn], bot=o[-topn:]))
    return out

def basket(C, syms, i, j):
    return statistics.fmean(C[s][j] / C[s][i] - 1 for s in syms)

def book(w, mode):
    """(long names, short names) of one window. mode: long / ls / spyhedge / spy / ew."""
    own, oth = (w["top"], w["bot"]) if LEGS[w["leg"]][3] == "top" else (w["bot"], w["top"])
    return {"long": (own, []), "ls": (own, oth), "spyhedge": (own, ["SPY"]), "spy": (["SPY"], []), "ew": (SECT, [])}[mode]

def equity(dates, C, W, mode, cost=0.0, start=0):
    """daily marked equity of a 100%-per-side book that is in cash outside the windows. cost = % per side per leg turn."""
    day = defaultdict(float)
    for w in W:
        L, S = book(w, mode); sides = 1 + bool(S)
        # baskets are equal weighted at entry and not rebalanced inside the window
        def val(names, u): return statistics.fmean(C[s][u] / C[s][w["i"]] for s in names)
        def nav(u): return val(L, u) - (val(S, u) - 1 if S else 0)
        for t in range(w["i"] + 1, w["j"] + 1): day[t] += nav(t) / nav(t - 1) - 1
        day[w["i"]] -= sides * cost / 100; day[w["j"]] -= sides * cost / 100
    eq = [1.0]; rets = []
    for t in range(start, len(dates)):
        r = day.get(t, 0.0); rets.append((dates[t], r)); eq.append(eq[-1] * (1 + r))
    return eq, rets

def stats(eq, rets):
    yrs = len(rets) / 252; peak = eq[0]; dd = 0
    for e in eq:
        peak = max(peak, e); dd = max(dd, 1 - e / peak)
    sd = statistics.pstdev([r for _, r in rets])
    ys = {}
    for d, r in rets: ys[d[:4]] = ys.get(d[:4], 1.0) * (1 + r)
    return dict(ret=(eq[-1] - 1) * 100, ann=(eq[-1] ** (1 / yrs) - 1) * 100, dd=dd * 100,
                sh=statistics.fmean(r for _, r in rets) / sd * 252 ** .5 if sd else 0,
                years={y: round((v - 1) * 100, 1) for y, v in ys.items()})

def pf(xs):
    g = sum(x for x in xs if x > 0); l = -sum(x for x in xs if x < 0)
    return round(g / l, 2) if l else float("inf")

def window_pnl(C, w, mode, cost):
    L, S = book(w, mode); r = basket(C, L, w["i"], w["j"])
    if S: r -= basket(C, S, w["i"], w["j"])
    return r * 100 - 2 * cost * (1 + bool(S))

def excess(dates, C, W, lo="0", hi="9"):
    """mean per-window return of the chosen basket over the 9-sector equal weight (bp), and its t-stat."""
    x = [(basket(C, book(w, "long")[0], w["i"], w["j"]) - basket(C, SECT, w["i"], w["j"])) * 1e4
         for w in W if lo <= dates[w["i"]][:4] <= hi]
    if len(x) < 3: return (0.0, 0.0, len(x))
    return (statistics.fmean(x), statistics.fmean(x) / (statistics.stdev(x) / len(x) ** .5), len(x))

if __name__ == "__main__":
    import lab, sweep, challenger, research
    import portfolio_test as PT
    from lab_52wh import row
    from lab_rotation import mk, monthly_corr
    from lab_smallacct import live_trades
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_trigabl import trades as live_like
    bars = lab.load_bars(); dates, C = align(bars)
    W = {l: windows(dates, C, l) for l in LEGS}
    ALL = [w for l in LEGS for w in W[l]]
    start = min(w["i"] for w in ALL)
    print("aligned", dates[0], dates[-1], "first trade", dates[start], {l: len(v) for l, v in W.items()})
    sets = {"PRE": W["PRE"], "D1": W["D1"], "REV": W["REV"], "COMPOSITE": ALL}
    print("\n== A. books (100% per side, cash otherwise), daily marked ==")
    for cost in (0.0, 0.02, 0.05):
        print(f"-- cost {cost}% per side")
        for name, ww in sets.items():
            for mode in ("long", "ls", "spyhedge", "spy", "ew"):
                s = stats(*equity(dates, C, ww, mode, cost, start))
                p = [window_pnl(C, w, mode, cost) for w in ww]
                sub = {a: pf([window_pnl(C, w, mode, cost) for w in ww if a[:4] <= dates[w["i"]][:4] <= a[5:]]) for a in ("2021-2023", "2024-2025")}
                ys = {y: pf([window_pnl(C, w, mode, cost) for w in ww if dates[w["i"]][:4] == y]) for y in sorted({dates[w["i"]][:4] for w in ww})}
                cut = (datetime.date.fromisoformat(dates[-1]) - datetime.timedelta(days=365)).isoformat()
                l12 = pf([window_pnl(C, w, mode, cost) for w in ww if dates[w["i"]] >= cut])
                print(f"{name:9} {mode:8} n={len(p):3} win={100*sum(x>0 for x in p)/len(p):4.1f} PF={pf(p):5} ret={s['ret']:6.1f} ann={s['ann']:5.1f} dd={s['dd']:5.1f} sh={s['sh']:5.2f} L12={l12} 21-23/24-25={list(sub.values())} PFy={ys} RETy={s['years']}")
    bh = [1.0] + [C["SPY"][t] / C["SPY"][start] for t in range(start, len(dates))]
    s = stats(bh, [(dates[t], C["SPY"][t] / C["SPY"][t-1] - 1) for t in range(start, len(dates))])
    print("SPY buy&hold", {k: (round(v, 2) if k != "years" else v) for k, v in s.items()})

    print("\n== B. basket minus 9-sector equal weight, bp per window (t) ==")
    for name, ww in sets.items():
        for a, b in (("2021", "2023"), ("2024", "2025"), ("2021", "2026")):
            m, t, n = excess(dates, C, ww, a, b); print(f"{name:9} {a}-{b}: {m:6.1f}bp t={t:5.2f} n={n}")
    oos = [w for w in ALL if dates[w["i"]] >= "2026-07-01"]
    print("after the article's sample (entries >= 2026-07-01): n", len(oos),
          {m: round(sum(window_pnl(C, w, m, 0.0) for w in oos), 2) for m in ("long", "ls", "spyhedge", "ew")})

    print("\n== C. calendar placebo: same legs moved by k sessions ==")
    res = {}
    for k in range(0, 21):
        S = {l: windows(dates, C, l, shift=k) for l in LEGS}; S["COMPOSITE"] = [w for l in LEGS for w in S[l]]
        for name, ww in S.items():
            res.setdefault(name, []).append((excess(dates, C, ww)[0], stats(*equity(dates, C, ww, "ls", 0.0, start))["ret"],
                                             stats(*equity(dates, C, ww, "long", 0.0, start))["ret"]))
    for name, v in res.items():
        for j, lbl in enumerate(("excess bp", "ls ret", "long ret")):
            x = [a[j] for a in v]
            print(f"{name:9} {lbl:9} published={x[0]:6.1f} median shifted={statistics.median(x[1:]):6.1f} rank {1+sum(a > x[0] for a in x[1:])}/21 range {min(x):.1f}..{max(x):.1f}")

    print("\n== D. random 3-of-9 picks on the published calendar (2000 draws) ==")
    rng = random.Random(98)
    for name, ww in sets.items():
        real = excess(dates, C, ww)[0]; beat = 0
        for _ in range(2000):
            fake = []
            for w in ww:
                p = rng.sample(SECT, 3); fake.append(dict(w, top=p, bot=p))
            beat += real > excess(dates, C, fake)[0]
        print(f"{name:9} real {real:.1f}bp beats {beat/20:.1f}% of random")

    print("\n== E. robustness: ranking lag 1 day, other lookbacks, top-2 / top-4 ==")
    for lbl, kw_ in (("rank at close-1", dict(lag_rank=1)), ("lookback 126", dict(lb=126)), ("lookback 63", dict(lb=63)), ("top2", dict(topn=2)), ("top4", dict(topn=4))):
        ww = [w for l in LEGS for w in windows(dates, C, l, **kw_) if w["i"] >= start]
        a = stats(*equity(dates, C, ww, "long", 0.02, start)); b = stats(*equity(dates, C, ww, "ls", 0.02, start))
        m, t, _ = excess(dates, C, ww)
        print(f"{lbl:16} long ret={a['ret']:6.1f} dd={a['dd']:5.1f} sh={a['sh']:.2f} | ls ret={b['ret']:6.1f} sh={b['sh']:.2f} | excess {m:.1f}bp t={t:.2f}")

    print("\n== F. long-only sleeve in the champion portfolio simulator (10% x 12, 4/day, 0.05% slip) ==")
    AS, ctx = sweep.load_all(); last = bars["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    idx = {s: {b["t"][:10]: k for k, b in enumerate(bars[s])} for s in SECT}
    def sleeve(ww, gate=False):
        out = []
        for w in ww:
            if gate and not ctx["a200"].get(dates[w["i"]], False): continue
            for s in book(w, "long")[0]:
                out.append(mk(bars[s], idx[s][dates[w["i"]]], idx[s][dates[w["j"]]], s, -1000))
        return out
    ref = live_trades(AS, ctx)
    ll = live_like(AS, ctx, breadth_series(AS), feats(AS), "live:AEF", cooldown=0)
    P0 = row("LIVE ref (documented)", ref, kw, cut); P1 = row("LIVE-like (cooldown 0)", ll, kw, cut)
    for nm, ww, g in (("sleeve COMPOSITE", ALL, False), ("sleeve COMPOSITE SPY>200d", ALL, True), ("sleeve PRE", W["PRE"], False), ("sleeve D1", W["D1"], False), ("sleeve REV", W["REV"], False)):
        T = sleeve(ww, g); P = row(nm, T, kw, cut)
        print(f"   monthly corr with LIVE: {monthly_corr(P['trades'], P0['trades'])}")
        row("   + LIVE ref", ref + T, kw, cut); row("   + LIVE-like", ll + T, kw, cut)
