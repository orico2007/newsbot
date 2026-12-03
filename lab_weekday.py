"""Lab run 125 (2026-12-03): same-weekday momentum (web idea: Da & Zhang, "Same-Weekday Momentum"; Keloharju et al.).
A stock's average return on one weekday over the prior t-12..t-2 months predicts its return on that weekday.
Tested (1) as a daily long sleeve (buy at the close, sell at the next close) and (2) as a conditioner of the live
mean-reversion setup. Closes only; the signal for session d uses returns from sessions at least 21 before d.
2026 is dropped (sealed). Backtest only."""
import datetime, statistics, random
import lab, sweep, challenger, research
import portfolio_test as PT
import lab_filteraudit as FA
from sweep import SLIP
from lab_breadth import breadth_series
from lab_sector import feats

LOOK, SKIP, MIN_OBS, TOP = 252, 21, 30, 12

def weekday(d): return datetime.date.fromisoformat(d[:10]).weekday()

def swm_scores(dates, closes, look=LOOK, skip=SKIP, same=True):
    """score(i, wd): mean daily return on weekday wd (same=False: on all OTHER weekdays) over sessions
    (i-look, i-skip]. None when there is not enough history."""
    wds = [weekday(d) for d in dates]
    rets = [None] + [closes[k] / closes[k - 1] - 1 for k in range(1, len(closes))]
    def score(i, wd):
        if i - look < 0: return None
        xs = [rets[k] for k in range(i - look + 1, i - skip + 1) if (wds[k] == wd) == same]
        return sum(xs) / len(xs) if len(xs) >= min(MIN_OBS, (look - skip) // 7) else None
    return score

def panel(AS, calendar, look=LOOK, skip=SKIP, same=True):
    """for every session d (except the first): {sym: (score for d, return close[d-1]->close[d])}.
    The weekday of d is known the evening before from the exchange calendar."""
    out = {}
    for sym, A in AS.items():
        t = [x[:10] for x in A["t"]]; c = A["c"]; sc = swm_scores(t, c, look, skip, same)
        for i in range(1, len(c)):
            v = sc(i, weekday(t[i]))
            if v is not None and t[i] in calendar: out.setdefault(t[i], {})[sym] = (v, c[i] / c[i - 1] - 1)
    return {d: x for d, x in out.items() if len(x) >= 50}

def daily_legs(P, top=TOP):
    """per day: (date, top-basket return, bottom-basket return, universe return, top-basket symbols), gross fractions."""
    out = []
    for d in sorted(P):
        r = sorted(P[d].items(), key=lambda kv: (-kv[1][0], kv[0]))
        mean = lambda xs: sum(v[1] for _, v in xs) / len(xs)
        out.append((d, mean(r[:top]), mean(r[-top:]), mean(r), [s for s, _ in r[:top]]))
    return out

def summar(rows):
    n = len(rows)
    ex = [r[1] - r[3] for r in rows]; ls = [r[1] - r[2] for r in rows]
    tstat = lambda x: statistics.mean(x) / statistics.stdev(x) * len(x) ** 0.5
    return (f"days={n} top={1e4*statistics.mean(r[1] for r in rows):6.1f}bp univ={1e4*statistics.mean(r[3] for r in rows):5.1f}bp "
            f"top-univ={1e4*statistics.mean(ex):5.1f}bp (t={tstat(ex):5.2f}) top-bottom={1e4*statistics.mean(ls):5.1f}bp (t={tstat(ls):5.2f})")

def sleeve(AS, P, top=TOP, slip=SLIP):
    out = []; idx = {s: {x[:10]: i for i, x in enumerate(A["t"])} for s, A in AS.items()}
    for d in sorted(P):
        r = sorted(P[d].items(), key=lambda kv: (-kv[1][0], kv[0]))[:top]
        for sym, (v, _) in r:
            A = AS[sym]; i = idx[sym][d]
            pnl = (A["c"][i] * (1 - slip / 100) / (A["c"][i - 1] * (1 + slip / 100)) - 1) * 100
            out.append(dict(sym=sym, t=A["t"][i - 1], te=A["t"][i], t_exit=A["t"][i], pnl_pct=pnl, R=pnl / 2, held=1, side="long", score=v))
    return out

def years(T, a, b): return research.stat([t for t in T if a <= t["t"][:4] <= b])["pf_pct"]

def show(name, T, port=challenger.DEF_PORT, l12="2025"):
    P = lab.portfolio(T, **port); tt = P["trades"]
    ys = {y: years(tt, y, y) for y in sorted({t["t"][:4] for t in tt})}
    print(f"{name:46} n={P['n']:5} win={P['win']:5} PF={P['pf_pct']:5} ret={P['ret_pct']:6} mdd={P['mdd']:5} | "
          f"21-23 {years(tt,'2021','2023')} 24-25 {years(tt,'2024','2025')} | L12(2025) {years(tt,l12,l12)} | {ys}")
    return P

def percentiles(AS, sig, P_by_horizon):
    """cross-sectional percentile (0..1) of each signal's score among all stocks, averaged over the next k sessions."""
    out = []
    for s in sig:
        A = AS[s["sym"]]; vals = []
        for h in range(1, P_by_horizon[1] + 1):
            if s["i"] + h >= len(A["t"]): break
            day = P_by_horizon[0].get(A["t"][s["i"] + h][:10])
            if not day or s["sym"] not in day: continue
            v = day[s["sym"]][0]
            vals.append(sum(x[0] < v for x in day.values()) / (len(day) - 1))
        out.append(sum(vals) / len(vals) if vals else None)
    return out

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    cal = {b["t"][:10] for b in lab.load_bars()["SPY"]}
    sealed = lambda P: {d: v for d, v in P.items() if d < "2026"}
    P = sealed(panel(AS, cal))
    print("panel", min(P), max(P), "days", len(P))
    print("\n== 1. replication, gross, daily close-to-close (top/bottom 12 of ~130)")
    variants = {"same weekday t-12..t-2 (primary)": P,
                "OTHER weekdays t-12..t-2 (control)": sealed(panel(AS, cal, same=False)),
                "same weekday, no skip": sealed(panel(AS, cal, skip=1)),
                "same weekday 6 months": sealed(panel(AS, cal, look=126))}
    start = min(P)
    for nm, Q in variants.items():
        legs = [r for r in daily_legs({d: v for d, v in Q.items() if d >= start})]
        print(f"-- {nm}")
        for lab_, a, b in (("all", "0", "9"), ("21-23", "2021", "2023"), ("24-25", "2024", "2025")):
            print(f"   {lab_:6}", summar([r for r in legs if a <= r[0][:4] <= b]))
        print("   by year top-univ bp:", {y: round(1e4 * statistics.mean(r[1] - r[3] for r in legs if r[0][:4] == y), 1) for y in sorted({r[0][:4] for r in legs})})
    legs = daily_legs(P)
    turn = statistics.mean(1 - len(set(a[4]) & set(b[4])) / TOP for a, b in zip(legs, legs[1:]))
    print(f"share of the top basket replaced from one day to the next: {turn:.2f}")

    print("\n== 2. sleeve, 12 names daily, portfolio 10% x 12")
    port = dict(challenger.DEF_PORT, per_day=12)
    for slip in (0.0, 0.02, SLIP):
        T = sleeve(AS, P, slip=slip)
        show(f"sleeve, slippage {slip}%/side", T, port)

    print("\n== 3. conditioner of the live setup (flat size)")
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    sig = [s for s in raw if FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"]) and s["d"][:4] < "2026"]
    full = panel(AS, cal)
    def trades(keep):
        out = []
        for s in keep:
            r = sweep.sim(AS[s["sym"]], s["i"], "long", FA.LIVE["stop"], "prevhl", FA.LIVE["hold"])
            if r: out.append(dict(r, sym=s["sym"], t_exit=r["te"], side="long", score=s["score"]))
        return out
    pc = {k: percentiles(AS, sig, (full, k)) for k in (1, 3)}
    have = [j for j, v in enumerate(pc[1]) if v is not None and pc[3][j] is not None]
    base = [sig[j] for j in have]
    print("live signals pre-2026:", len(sig), "with a weekday score:", len(base))
    show("LIVE ref (signals with a score)", trades(base))
    for k in (1, 3):
        for nm, cond in ((f"next {k}d weekday pct >= 0.5", lambda v: v >= .5), (f"next {k}d weekday pct < 0.5", lambda v: v < .5),
                         (f"next {k}d weekday pct >= 0.67", lambda v: v >= .67), (f"next {k}d weekday pct <= 0.33", lambda v: v <= .33)):
            show(nm, trades([sig[j] for j in have if cond(pc[k][j])]))
        tilted = []
        for j in have:
            for t in trades([sig[j]]): tilted.append(dict(t, pnl_pct=t["pnl_pct"] * (1.25 if pc[k][j] >= .5 else .75)))
        show(f"size 1.25/0.75 by next {k}d pct (size-wtd)", tilted)
    print("\nplacebo for the 3d size tilt: same multipliers shuffled across signals")
    base_t = [trades([sig[j]]) for j in have]
    ms = [1.25 if pc[3][j] >= .5 else .75 for j in have]
    def run(m): return lab.portfolio([dict(t, pnl_pct=t["pnl_pct"] * x) for ts, x in zip(base_t, m) for t in ts], **challenger.DEF_PORT)
    real = run(ms); rng = random.Random(7); null = []
    for _ in range(500):
        m = ms[:]; rng.shuffle(m); null.append(run(m))
    print(f"  mean multiplier {sum(ms) / len(ms):.2f}; share of shuffles the real tilt beats: " +
          ", ".join(f"{k} {100 * sum(p[k] < real[k] for p in null) / len(null):.0f}%" for k in ("pf_pct", "ret_pct")))
    print("\nper-signal correlation, percentile vs trade P&L:")
    for k in (1, 3):
        pairs = [(pc[k][j], t["pnl_pct"]) for j in have for t in trades([sig[j]])]
        print(f"  next {k}d: {statistics.correlation([a for a, _ in pairs], [b for _, b in pairs]):.3f}  (n={len(pairs)})")

if __name__ == "__main__":
    main()
