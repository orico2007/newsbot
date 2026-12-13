"""Lab run 207: Zarattini & Antonacci industry trend-following ("A Century of Profitable Industry Trends", web idea).
Entry: close >= min(Donchian 20d high, EMA20 + 2*1.4*mean|dClose|20) of the day before. Exit: close <= trailing stop, the running
max of max(Donchian 40d low, EMA40 - 2*1.4*mean|dClose|40). Weight = (2% / N) / 14d volatility, max 20% per asset, total capped.
Sleeve on sector/industry ETFs (and, separately, on single stocks). Backtest only; 2026 sealed. Price only: no dividends, cash 0.
Sources: https://arxiv.org/html/2412.14361v1 , https://concretumgroup.com/backtest-a-profitable-trend-following-strategy/"""
import statistics
import lab, market, research
import lab_gtaa as G

END, START, SLIP = "2026", "2020-10-01", 0.05          # SLIP: % per side on traded value
ETFS = sorted(set(market.SECTORS) | {"SMH", "XBI", "ITA"})
NOT_STOCK = set(ETFS) | {"SPY", "QQQ", "IWM", "DIA", "VIXY"}

def bands(c, up_n=20, down_n=40, k=2.0, adj=1.4):
    """(upper, lower) per day, each known at that day's close; None until the window is full."""
    d = [0.0] + [abs(c[i] - c[i - 1]) for i in range(1, len(c))]
    def one(n, sign):
        out, e, a = [None] * len(c), c[0], 2 / (n + 1)
        for i in range(len(c)):
            e += a * (c[i] - e)
            if i < n: continue
            kelt = e + sign * k * adj * sum(d[i - n + 1:i + 1]) / n
            w = c[i - n + 1:i + 1]
            out[i] = min(max(w), kelt) if sign > 0 else max(min(w), kelt)
        return out
    return one(up_n, 1), one(down_n, -1)

def positions(c, **kw):
    """held[i] = in the position after the close of day i (entries and exits fill at that close)."""
    up, dn = bands(c, **kw); held = [False] * len(c); on = False; stop = 0.0
    for i in range(1, len(c)):
        if on:
            stop = max(stop, dn[i - 1])
            if c[i] <= stop: on = False
        elif up[i - 1] is not None and dn[i] is not None and c[i] >= up[i - 1] and c[i] > dn[i]:
            on, stop = True, dn[i]
        held[i] = on
    return held

def vol14(c, i):
    r = [c[j] / c[j - 1] - 1 for j in range(i - 13, i + 1)]
    return statistics.pstdev(r)

def trades_of(dates, c, held, slip=SLIP):
    """closed trades (an open one is marked at the last close): entry date, % net of both sides, sessions held."""
    out, e = [], None
    for i in range(len(c)):
        if held[i] and e is None: e = i
        elif e is not None and (not held[i] or i == len(c) - 1):
            out.append(dict(t=dates[e], pnl_pct=(c[i] / c[e] - 1) * 100 - 2 * slip, R=(c[i] / c[e] - 1) * 100 - 2 * slip, held=i - e)); e = None
    return out

def sleeve(bars, syms, days, cap=1.0, per=0.20, target=0.02, timed=True, slip=SLIP, **kw):
    """daily returns of the sleeve plus its trades. timed=False holds every asset all the time (no-timing control)."""
    A = {}
    for s in syms:
        rows = [b for b in bars[s] if "2019" <= b["t"][:10] < END]
        c = [b["c"] for b in rows]; ds = [b["t"][:10] for b in rows]
        h = positions(c, **kw) if timed else [True] * len(c)
        A[s] = dict(c=c, ds=ds, h=h, ix={d: i for i, d in enumerate(ds)})
    T = [dict(t, sym=s) for s, a in A.items() for t in trades_of(a["ds"], a["c"], a["h"], slip) if t["t"] >= START]
    w, out, turn, used = {}, {}, 0.0, []
    for d in [d for d in days if d >= START]:
        moves = {s: A[s]["c"][A[s]["ix"][d]] / A[s]["c"][A[s]["ix"][d] - 1] - 1 for s in w if d in A[s]["ix"]}
        r = sum(w[s] * moves.get(s, 0.0) for s in w)
        w = {s: w[s] * (1 + moves.get(s, 0.0)) / (1 + r) for s in w}
        live = {s: a["ix"][d] for s, a in A.items() if d in a["ix"] and a["ix"][d] >= 40}
        new = {}
        for s, i in live.items():
            if not A[s]["h"][i]: continue
            sd = vol14(A[s]["c"], i)
            if sd > 0: new[s] = min(per, target / len(live) / sd)
        tot = sum(new.values())
        if tot > cap: new = {s: v * cap / tot for s, v in new.items()}
        t = sum(abs(new.get(s, 0) - w.get(s, 0)) for s in set(new) | set(w))
        r -= t * slip / 100; turn += t; w = new; out[d] = r; used.append(sum(new.values()))
    return out, T, turn / (len(out) / 252), statistics.mean(used)

def trade_line(T):
    s = research.stat(T)
    ys = " ".join(f"{y}:{research.stat([t for t in T if t['t'][:4] == y])['pf_pct']}" for y in sorted({t["t"][:4] for t in T}))
    return f"  trades={len(T)} win={s['win']} PF={s['pf_pct']} avg%={s['avg_pct']} held={statistics.mean(t['held'] for t in T):.0f}d | PF by entry year {ys}"

def show(name, rets):
    a = G.stats(rets); e, l = G.stats(rets, "2020", "2022"), G.stats(rets, "2023", "2025"); y1 = G.stats(rets, "2025", "2025")
    ys = " ".join(f"{y}:{G.stats(rets, y, y)['ret']:.1f}/{G.stats(rets, y, y)['mpf']:.2f}" for y in sorted({d[:4] for d in rets}))
    print(f"{name:40} ret={a['ret']:6.1f} mdd={a['mdd']:5.1f} sh={a['sharpe']:5.2f} mPF={a['mpf']:5.2f} | 20-22 {e['ret']:5.1f}/{e['sharpe']:5.2f} "
          f"23-25 {l['ret']:5.1f}/{l['sharpe']:5.2f} | 2025 {y1['ret']:5.1f}/{y1['sharpe']:5.2f}\n{'':40} year ret/mPF {ys}", flush=True)

VARIANTS = [("PRIMARY ETFs 20/40 cap 100%", "etf", {}),
            ("ETFs 20/40 cap 200% (paper, needs margin)", "etf", dict(cap=2.0)),
            ("ETFs 20/20 cap 100%", "etf", dict(down_n=20)),
            ("ETFs 20/60 cap 100%", "etf", dict(down_n=60)),
            ("STOCKS 20/40 cap 100%", "stk", {})]

if __name__ == "__main__":
    bars = lab.load_bars(); days = [b["t"][:10] for b in bars["SPY"] if "2019" <= b["t"][:10] < END]      # drops a stray 2018 SPY bar
    U = {"etf": [s for s in ETFS if s in bars], "stk": [s for s in bars if s not in NOT_STOCK and len(bars[s]) >= 300]}
    print("data", days[0], days[-1], "| start", START, "| ETFs", len(U["etf"]), "stocks", len(U["stk"]), "| variants", len(VARIANTS))
    R = {}
    for nm, u, kw in VARIANTS:
        R[nm], T, turn, used = sleeve(bars, U[u], days, **kw)
        show(nm, R[nm]); print(trade_line(T) + f" | mean invested {used:.0%} turn/yr {turn:.1f}x")
    print("\n== controls: same sizing, no timing")
    C = {}
    for u in ("etf", "stk"):
        C[u], _, turn, used = sleeve(bars, U[u], days, timed=False)
        show(f"always long {u}, vol-sized", C[u]); print(f"  mean invested {used:.0%} turn/yr {turn:.1f}x")
    spy = {b["t"][:10]: b["c"] for b in bars["SPY"]}
    show("SPY buy and hold", {d: (spy[d] / spy[days[i - 1]] - 1) if i else 0.0 for i, d in enumerate(days) if d >= START})

    print("\n== with the champion (marked to market daily, same days)")
    cr, inv, taken = G.champion_daily(days)
    P = VARIANTS[0][0]; cr = {d: cr[d] for d in R[P]}
    print("champion trades", len(taken), "| mean invested", round(100 * statistics.mean(inv[d] for d in cr), 1), "%")
    show("champion alone", cr)
    mon = lambda r: [sum(v for d, v in r.items() if d[:7] == m) for m in sorted({d[:7] for d in r})]
    for nm in (P, "STOCKS 20/40 cap 100%"):
        u = "etf" if "ETF" in nm else "stk"
        for share in (0.3, 0.6, 1.0):
            show(f"+ {share:.0%} {nm}"[:40], G.combine(cr, inv, R[nm], share))
            show(f"  control + {share:.0%} always long {u}", G.combine(cr, inv, C[u], share))
        print(f"{'':40} monthly corr: sleeve~champion {statistics.correlation(mon(cr), mon(R[nm])):.2f}, sleeve~its control {statistics.correlation(mon(C[u]), mon(R[nm])):.2f}")
