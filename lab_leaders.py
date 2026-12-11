"""Lab run 193 (2026-12-11): WASHOUT LEADERS (own idea). On a market-wide washout day (the live breadth rule: >=10% of the
universe at RSI2<10, SPY above its 200d), buy the uptrend stocks that held up BEST against SPY and hold for weeks.
Opposite stock pick of the champion on the same days. Backtest only.
`python3 lab_leaders.py` uses 2021-25 only; `python3 lab_leaders.py 2026` is the one-time look at the frozen primary."""
import random, statistics, sys
from collections import defaultdict

PRIMARY = ("rs5", 20)    # ranker, hold in sessions (fixed before the first run)
TOP = 4

def excess(ret_now, ret_then, spy_now, spy_then):
    """stock return minus SPY return over the same window, in %."""
    return (ret_now / ret_then - spy_now / spy_then) * 100

def pick(cands, key, top=TOP, low=False):
    """the `top` candidates of one day by key (highest first; low=True takes the weakest)."""
    return sorted(cands, key=key, reverse=not low)[:top]

def mtm_dd(trades, close, calendar, size_pct=10.0):
    """max drawdown (% of start capital) of a daily marked-to-market curve, not compounded."""
    ent, ex = defaultdict(list), defaultdict(list)
    for t in trades: ent[t["t"]].append(t); ex[t["t_exit"]].append(t)
    realised, open_, peak, dd = 0.0, {}, 100.0, 0.0
    for d in calendar:
        for t in ex[d]:
            if open_.pop(id(t), None) is not None: realised += size_pct * t["pnl_pct"] / 100
        for t in ent[d]: open_[id(t)] = (t, close(t["sym"], d))
        eq = 100 + realised + sum(size_pct * (close(t["sym"], d) / px - 1) for t, px in open_.values())
        peak = max(peak, eq); dd = max(dd, (peak - eq) / peak * 100)
    return round(dd, 1)

def corr(a, b):
    ks = sorted(set(a) | set(b)); x = [a.get(k, 0) for k in ks]; y = [b.get(k, 0) for k in ks]
    return round(statistics.correlation(x, y), 2) if len(ks) > 3 and len(set(x)) > 1 and len(set(y)) > 1 else None

def main():
    import lab, sweep, challenger, market
    import portfolio_test as PT
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_52wh import row
    year = sys.argv[1:] == ["2026"]
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    spy = lab.load_bars()["SPY"]; sc = {b["t"][:10]: b["c"] for b in spy}; cal = [b["t"][:10] for b in spy]
    B = breadth_series(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    last_px = {}
    def close(s, d):
        i = IX[s].get(d)
        if i is not None: last_px[s] = AS[s]["c"][i]
        return last_px[s]
    # eligible (uptrend) stocks per day, with the three rank values
    elig = defaultdict(list)
    for s, A in AS.items():
        c = A["c"]
        for i in range(252 if len(c) > 400 else 205, len(c) - 2):
            d = A["t"][i]
            if (d[:4] == "2026") != year or not ctx["a200"].get(d, False) or d not in sc: continue
            if not sweep.trend_ok(A, i, "long", "s50_200"): continue
            if A["t"][i - 5] not in sc or A["t"][i - 10] not in sc: continue
            elig[d].append(dict(sym=s, i=i, rs5=excess(c[i], c[i - 5], sc[d], sc[A["t"][i - 5]]),
                                rs10=excess(c[i], c[i - 10], sc[d], sc[A["t"][i - 10]]),
                                high=c[i] / max(A["h"][max(0, i - 251):i + 1])))
    wash = sorted(d for d in elig if B.get(d, (0, 0))[0] >= 0.10)
    calm = sorted(d for d in elig if B.get(d, (0, 0))[0] < 0.10)
    cache = {}
    def trade(x, d, hold, score):
        k = (x["sym"], x["i"], hold)
        if k not in cache:
            r = sweep.sim(AS[x["sym"]], x["i"], "long", 4.0, "none", hold)
            if r: r.update(sym=x["sym"], t_exit=r["te"], side="long",
                           alpha_x=r["pnl_pct"] - (sc.get(r["te"], sc[r["t"]]) / sc[r["t"]] - 1) * 100)
            cache[k] = r
        return dict(cache[k], score=score) if cache[k] else None
    def sleeve(ranker, hold, days=wash, low=False, rng=None):
        out = []
        for d in days:
            c = elig[d]
            sel = rng.sample(c, min(TOP, len(c))) if rng else pick(c, lambda x: x[ranker], low=low)
            for n, x in enumerate(sel):
                t = trade(x, d, hold, TOP - n)
                if t: out.append(t)
        return out
    flat = FA.build(AS, FA.raw_signals(AS, ctx, B, feats(AS)))
    champ = [t for t in challenger.stack3cap(flat) if (t["t"][:4] == "2026") == year]
    cut = "2026-01-01" if year else "2025-01-01"
    def monthly(tr):
        m = defaultdict(float)
        for t in tr: m[t["t_exit"][:7]] += kw["size_pct"] * t["pnl_pct"] / 100
        return m
    CP = lab.portfolio(champ, **kw); cm = monthly(CP["trades"])
    def show(name, T, halves=True, extra=True):
        P = row(name, T, kw, cut); tt = P["trades"]
        if extra:
            print(f"      excess vs SPY per trade {statistics.mean(t['alpha_x'] for t in tt):+.2f}%  held {statistics.mean(t['held'] for t in tt):.1f}  "
                  f"MTM DD {mtm_dd(tt, close, [d for d in cal if d >= min(t['t'] for t in tt)])}  monthly corr with champion {corr(cm, monthly(tt))}")
        if halves and not year:
            for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
                X = FA.span(T, a, b)
                if X:
                    Q = row("   " + lbl, X, kw, cut)
                    if extra: print(f"      excess {statistics.mean(t['alpha_x'] for t in Q['trades']):+.2f}%")
        return P
    print("data through", cal[-1], "| washout days", len(wash), "| other bull days", len(calm))
    row("champion", champ, kw, cut)
    print("champion MTM DD", mtm_dd(CP["trades"], close, [d for d in cal if d >= min(t['t'] for t in CP['trades'])]))
    combo = lambda S: [dict(t, score=t["score"] + 1e6) for t in champ] + S
    if year:
        S = sleeve(*PRIMARY); show("2026 primary sleeve", S); show("2026 champion + primary", combo(S), extra=False)
        return
    for rk in ("rs5", "rs10", "high"):
        for h in (10, 20, 40):
            show(f"leaders {rk} hold{h}" + (" PRIMARY" if (rk, h) == PRIMARY else ""), sleeve(rk, h))
    print("\n== controls (hold 20)")
    show("laggards rs5 (weakest in uptrend)", sleeve("rs5", 20, low=True))
    show("leaders rs5 on NON-washout bull days", sleeve("rs5", 20, days=calm))
    rng = random.Random(193); N = []
    for _ in range(200):
        P = lab.portfolio(sleeve("rs5", 20, rng=rng), **kw)
        N.append((P["pf_pct"], P["ret_pct"], statistics.mean(t["alpha_x"] for t in P["trades"])))
    real = lab.portfolio(sleeve(*PRIMARY), **kw)
    mine = (real["pf_pct"], real["ret_pct"], statistics.mean(t["alpha_x"] for t in real["trades"]))
    for j, nm in enumerate(("PF", "return", "excess")):
        print(f"  random uptrend picks on the same days: {nm} median {sorted(n[j] for n in N)[100]:.2f}, primary {mine[j]:.2f} beats {FA.percentile(mine[j], [n[j] for n in N])}%")
    print("\n== combined with the champion (12 shared slots, champion first)")
    show("champion + primary", combo(sleeve(*PRIMARY)), extra=False)

if __name__ == "__main__":
    main()
