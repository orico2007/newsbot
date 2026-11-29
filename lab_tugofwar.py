"""Lab run 96 (2026-11-29): monthly overnight / intraday return persistence ("tug of war").
Source: Lou, Polk, Skouras, JFE 2019, https://personal.lse.ac.uk/polk/research/TugOfWar.pdf
Daily-bar translation: overnight = open / prior close - 1, intraday = close / open - 1, each compounded over the formation window.
The paper uses a 9:30-10:00 VWAP open; this uses the daily bar's open (a deviation). Backtest only."""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg
from lab_stmom import NON_STOCKS, SLEEVE_PORT, month_ends, tstat
from sweep import sim

def split(o, c, i, n):
    """compounded (overnight, intraday) return of the n sessions ending at index i; None without history."""
    if i - n < 0: return None
    on = intra = 1.0
    for j in range(i - n + 1, i + 1):
        on *= o[j] / c[j - 1]
        intra *= c[j] / o[j]
    return on - 1, intra - 1

def quintile(cands, key, top=True, frac=0.2):
    s = sorted(cands, key=lambda x: x[key], reverse=top)
    return s[:max(1, round(len(s) * frac))] if s else []

def pct_rank(value, values):
    """share of values strictly below value (0..1)."""
    return sum(v < value for v in values) / len(values) if values else None

def panel(AS, O, ends, ctx=None):
    """{(entry, next month-end): [candidate]}; ctx given = SPY>200d gate. Each candidate carries signals, the simulated
    close-to-close trade and the NEXT month's overnight / intraday components."""
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    out = {}
    for d, nx in zip(ends, ends[1:]):
        if d < "2021-07" or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s, A in AS.items():
            if s in NON_STOCKS: continue
            i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < 253: continue
            r = sim(A, i, "long", 4.0, "none", k - i)
            if not r: continue
            m, y, f = split(O[s], A["c"], i, 21), split(O[s], A["c"], i, 252), split(O[s], A["c"], k, k - i)
            r.update(sym=s, t_exit=r["te"], side="long", rule="tow", i=i, k=k,
                     on1=m[0], id1=m[1], on12=y[0], id12=y[1], gap1=m[0] - m[1], next_on=f[0] * 100, next_id=f[1] * 100,
                     next_cc=(A["c"][k] / A["c"][i] - 1) * 100)
            c.append(r)
        out[(d, nx)] = c
    return out

def by_period(ex):
    def f(lo, hi):
        v = [e for d, e in ex.items() if lo <= d[:4] <= hi]
        return f"{statistics.mean(v):+.2f} (t={tstat(v):+.1f}, n={len(v)})" if len(v) > 2 else "-"
    ys = {y: round(statistics.mean([e for d, e in ex.items() if d[:4] == y]), 2) for y in sorted({d[:4] for d in ex})}
    return f"21-23 {f('2021','2023')} | 24-25 {f('2024','2025')} | {ys}"

def excess(P, key, top, field):
    """monthly pick mean of `field` minus the equal-weight universe mean: removes market and survivor drift."""
    return {d: statistics.mean(t[field] for t in quintile(c, key, top)) - statistics.mean(t[field] for t in c)
            for (d, _), c in sorted(P.items()) if c}

def overnight_only(P, AS, O, key, top, cost_bps):
    """equal-weight basket bought at every close and sold at the next open; cost_bps is per side. Returns {year: compounded %}, total %, maxDD %."""
    daily = {}
    for _, c in sorted(P.items()):
        p = quintile(c, key, top) if key else c
        per = {}
        for t in p:
            A, o = AS[t["sym"]], O[t["sym"]]
            for j in range(t["i"], t["k"]):
                per.setdefault(A["t"][j + 1], []).append(o[j + 1] / A["c"][j] - 1)
        for d, v in per.items(): daily[d] = sum(v) / len(v) - 2 * cost_bps / 1e4
    eq = peak = 1.0; mdd = 0.0; ys = {}
    for d in sorted(daily):
        eq *= 1 + daily[d]; ys[d[:4]] = ys.get(d[:4], 1.0) * (1 + daily[d])
        peak = max(peak, eq); mdd = max(mdd, 1 - eq / peak)
    return {y: round((v - 1) * 100, 1) for y, v in ys.items()}, round((eq - 1) * 100, 1), round(mdd * 100, 1)

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); last = raw["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2
    O = {s: [b["o"] for b in raw[s]] for s in AS if s in raw}
    assert all(len(O[s]) == len(AS[s]["c"]) and raw[s][-1]["c"] == AS[s]["c"][-1] for s in AS)
    cal = sweep.build(raw["SPY"])["t"]; ends = month_ends(cal)
    G = panel(AS, O, ends, ctx); NG = panel(AS, O, ends)
    print("data through", last, "| months", len(NG), "gated", len(G), "| stocks/month", statistics.median(len(c) for c in NG.values()))
    gaps = [O[s][j] / AS[s]["c"][j - 1] - 1 for s in AS if s not in NON_STOCKS for j in range(1, len(O[s]))]
    print("overnight |gap|>25%:", sum(abs(g) > .25 for g in gaps), "of", len(gaps), "| open==prior close share", round(sum(g == 0 for g in gaps) / len(gaps), 4))

    print("\n-- A. decomposition (no gate): next-month excess vs universe, % per month, top and bottom quintile")
    for key in ("on1", "id1", "on12", "id12"):
        for top in (True, False):
            for field in ("next_on", "next_id", "next_cc"):
                print(f"  {key:5} {'top' if top else 'bot'} -> {field:8} {by_period(excess(NG, key, top, field))}")

    live = []
    B = breadth_series(AS); F = feats(AS); IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        d = t["t"][:10]; i = IX[t["sym"]].get(d)
        if i is None or i < 65 or B.get(d, (0, 0))[0] < .10: continue
        v = challenger.vol60(AS[t["sym"]], i)
        if v is not None and v >= 1.75 and zreg(AS[t["sym"]], i, 20) < -1.5:
            live.append(dict(t, i=i, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0)))
    print("\n-- B. monthly close-to-close sleeves (10% x 10, 4 ATR stop, SPY>200d)")
    row("LIVE ref", live, challenger.DEF_PORT, cut)
    V = [("V1 top ON 1m", "on1", True), ("V2 top ON 12m", "on12", True), ("V3 top ON-minus-ID 1m", "gap1", True),
         ("V4 top ID 1m", "id1", True), ("V5 bottom ID 1m", "id1", False), ("C1 bottom ON 1m (control)", "on1", False)]
    S = {}
    for name, key, top in V:
        T = [dict(t, score=t[key] if top else -t[key]) for _, c in sorted(G.items()) for t in quintile(c, key, top)]
        S[name] = T; row(name, T, SLEEVE_PORT, cut)
        print("     excess:", by_period(excess(G, key, top, "next_cc")))
    for name in list(S)[:3]:
        row("LIVE + " + name, live + S[name], challenger.DEF_PORT, cut)
    print("\n  random-pick placebo, 1000 draws (same months and pick counts)")
    for name, key, top in V[:5]:
        real = lab.portfolio(S[name], **SLEEVE_PORT); res = []
        for n in range(1000):
            rng = random.Random(n)
            T = [dict(t, score=rng.random()) for _, c in sorted(G.items()) for t in rng.sample(c, len(quintile(c, key, top)))]
            r = lab.portfolio(T, **SLEEVE_PORT); res.append((r["pf_pct"], r["ret_pct"]))
        print(f"  {name:28} PF beats {sum(real['pf_pct'] > a for a, _ in res)/10:.0f}% | return beats {sum(real['ret_pct'] > b for _, b in res)/10:.0f}%")

    print("\n-- C. overnight-only trading (buy every close, sell next open), equal weight, 100% invested, cost per side in bps")
    for name, key, top in (("top ON 1m", "on1", True), ("top ON 12m", "on12", True), ("whole universe", None, True)):
        for gname, P in (("gate", G), ("no gate", NG)):
            for cost in (0, 2, 5):
                ys, tot, dd = overnight_only(P, AS, O, key, top, cost)
                print(f"  {name:15} {gname:7} {cost}bp total={tot:8} dd={dd:5} {ys}")

    print("\n-- D. conditioner on LIVE trades: stock's cross-sectional rank (known at the signal close)")
    stocks = [s for s in AS if s not in NON_STOCKS]
    cache = {}
    def rank(t, n, part):
        d = t["t"][:10]
        if (d, n, part) not in cache:
            vals = {}
            for s in stocks:
                i = IX[s].get(d)
                x = split(O[s], AS[s]["c"], i, n) if i is not None else None
                if x: vals[s] = x[part]
            cache[(d, n, part)] = vals
        vals = cache[(d, n, part)]
        return pct_rank(vals[t["sym"]], list(vals.values())) if t["sym"] in vals else None
    base = [t for t in live if t["sym"] in stocks]
    row("LIVE stocks with 252d history", [t for t in base if t["i"] >= 252], challenger.DEF_PORT, cut)
    for nm, n, part in (("ON 252d", 252, 0), ("ON 21d", 21, 0), ("ID 252d", 252, 1)):
        for side, f in (("upper half", lambda r: r >= .5), ("lower half", lambda r: r < .5)):
            row(f"{nm} rank {side}", [t for t in base if (r := rank(t, n, part)) is not None and f(r)], challenger.DEF_PORT, cut)

# --- robustness of V4 (top intraday winners). Diagnostics only, added AFTER seeing V4; never used to pick a better setting.
def offset_ends(cal, offset, step=21):
    """rebalance dates every `step` sessions, shifted by `offset`, to remove dependence on the calendar month-end."""
    return cal[offset::step]

def robust_panel(AS, O, ends, ctx, form=21, skip=0):
    P = panel(AS, O, ends, ctx)
    for c in P.values():
        for t in list(c):
            x = split(O[t["sym"]], AS[t["sym"]]["c"], t["i"] - skip, form)
            t["sig"] = x[1]; t["mom"] = AS[t["sym"]]["c"][t["i"]] / AS[t["sym"]]["c"][t["i"] - 21] - 1
    return P

def robust():
    from lab_smallacct import simulate, stats
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); last = raw["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2
    O = {s: [b["o"] for b in raw[s]] for s in AS if s in raw}
    cal = sweep.build(raw["SPY"])["t"]; ends = month_ends(cal)
    def run(label, P, key="sig", frac=0.2, drop=()):
        T = [dict(t, score=t[key]) for _, c in sorted(P.items()) for t in quintile([x for x in c if x["sym"] not in drop], key, True, frac)]
        r = lab.portfolio(T, **SLEEVE_PORT)
        kept = {k: [x for x in c if x["sym"] not in drop] for k, c in P.items()}
        ex = {d: statistics.mean(t["next_cc"] for t in quintile(c, key, True, frac)) - statistics.mean(t["next_cc"] for t in c) for (d, _), c in kept.items() if c}
        a = [e for d, e in ex.items() if d < "2024"]; b = [e for d, e in ex.items() if "2024" <= d < "2026"]; z = [e for d, e in ex.items() if d >= "2026"]
        print(f"  {label:34} PF={r['pf_pct']:5} ret={r['ret_pct']:6} mdd={r['mdd']:5} | excess/period 21-23 {statistics.mean(a):+.2f} t={tstat(a):+.1f} | 24-25 {statistics.mean(b):+.2f} t={tstat(b):+.1f} | 26 {statistics.mean(z):+.2f}")
        return T, statistics.mean(a), statistics.mean(b)
    base = robust_panel(AS, O, ends, ctx)
    T4, *_ = run("V4 base (month-end, 21d, q5)", base)
    run("plain 1m total-return momentum", base, key="mom")
    for f in (0.1, 0.33): run(f"top fraction {f}", base, frac=f)
    for form in (10, 42, 63, 126): run(f"formation {form}d", robust_panel(AS, O, ends, ctx, form=form))
    run("skip last 3 sessions", robust_panel(AS, O, ends, ctx, skip=3))
    print("  -- rebalance every 21 sessions, 7 shifted calendars (no month-end dependence)")
    res = []
    for off in range(0, 21, 3):
        _, a, b = run(f"offset {off}", robust_panel(AS, O, offset_ends(cal, off), ctx)); res.append((a, b))
        run(f"offset {off} plain momentum", robust_panel(AS, O, offset_ends(cal, off), ctx), key="mom")
    print("  offsets with positive excess: 21-23", sum(a > 0 for a, _ in res), "/ 7 | 24-25", sum(b > 0 for _, b in res), "/ 7")
    cnt = {}
    for t in T4: cnt[t["sym"]] = cnt.get(t["sym"], 0.0) + t["pnl_pct"]
    top = sorted(cnt, key=cnt.get, reverse=True)[:10]
    print("  top-10 contributors:", top)
    run("drop top-5 contributors (hindsight)", base, drop=set(top[:5])); run("drop top-10 contributors", base, drop=set(top[:10]))
    live = []
    B = breadth_series(AS); F = feats(AS); IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        d = t["t"][:10]; i = IX[t["sym"]].get(d)
        if i is None or i < 65 or B.get(d, (0, 0))[0] < .10: continue
        v = challenger.vol60(AS[t["sym"]], i)
        if v is not None and v >= 1.75 and zreg(AS[t["sym"]], i, 20) < -1.5:
            live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0)))
    print("\n-- combined, realized-exit simulator")
    row("LIVE ref", live, challenger.DEF_PORT, cut)
    row("LIVE + V4 (shared 12 slots, 4/day)", live + T4, challenger.DEF_PORT, cut)
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if d >= "2021-01"]
    def mtm(name, T, **k):
        R = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, **k); s = stats(R, cut)
        print(f"  {name:40} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in R["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("-- dollar simulator, daily mark-to-market")
    a = mtm("LIVE", live, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    b = mtm("V4 alone 10% x 10", T4, size_pct=10, max_pos=10, per_day=10, gross_pct=100)
    mtm("LIVE + V4 10% each", live + T4, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    print("  monthly corr LIVE vs V4:", round(statistics.correlation(a, b), 2))
    spy = {d[:7]: c for d, c in zip(sweep.build(raw["SPY"])["t"], sweep.build(raw["SPY"])["c"]) if d >= "2020-12"}
    sv = [spy[m] for m in sorted(spy)]; sr = [y / x - 1 for x, y in zip(sv, sv[1:])]
    n = min(len(sr), len(b)); print("  monthly corr SPY vs V4:", round(statistics.correlation(sr[-n:], b[-n:]), 2))
