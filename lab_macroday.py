"""Lab run 151 (2026-12-06): the macro-announcement premium (web idea: Savor & Wilson, "How much do investors care about
macroeconomic risk?" and "Asset pricing: a tale of two days"): stocks, high-beta ones most, earn more on days with scheduled
CPI, jobs-report or FOMC news. Sources: https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Draft20111128p_edited.pdf
and https://www.bls.gov/bls/news-release/cpi.htm (CPI dates). FOMC dates come from lab_fomc; jobs-report dates are typed from
memory. Rules, fixed before the first run: A = union of the three; sleeve P buys at the close of the session BEFORE an A day the
highest 120d-beta stocks (beta known then), sells at the A day's close, 10% x 12, 4/day, 0.05% slippage each side.
Entries/exits 2021..2025; 2026 sealed. Backtest only."""
import random, statistics
from lab_fomc import FOMC

END = "2025-12-31"
CPI = """2021-01-13 2021-02-10 2021-03-10 2021-04-13 2021-05-12 2021-06-10 2021-07-13 2021-08-11 2021-09-14 2021-10-13 2021-11-10 2021-12-10
2022-01-12 2022-02-10 2022-03-10 2022-04-12 2022-05-11 2022-06-10 2022-07-13 2022-08-10 2022-09-13 2022-10-13 2022-11-10 2022-12-13
2023-01-12 2023-02-14 2023-03-14 2023-04-12 2023-05-10 2023-06-13 2023-07-12 2023-08-10 2023-09-13 2023-10-12 2023-11-14 2023-12-12
2024-01-11 2024-02-13 2024-03-12 2024-04-10 2024-05-15 2024-06-12 2024-07-11 2024-08-14 2024-09-11 2024-10-10 2024-11-13 2024-12-11
2025-01-15 2025-02-12 2025-03-12 2025-04-10 2025-05-13 2025-06-11 2025-07-15 2025-08-12 2025-09-11 2025-10-24 2025-12-18""".split()
JOBS = """2021-01-08 2021-02-05 2021-03-05 2021-04-02 2021-05-07 2021-06-04 2021-07-02 2021-08-06 2021-09-03 2021-10-08 2021-11-05 2021-12-03
2022-01-07 2022-02-04 2022-03-04 2022-04-01 2022-05-06 2022-06-03 2022-07-08 2022-08-05 2022-09-02 2022-10-07 2022-11-04 2022-12-02
2023-01-06 2023-02-03 2023-03-10 2023-04-07 2023-05-05 2023-06-02 2023-07-07 2023-08-04 2023-09-01 2023-10-06 2023-11-03 2023-12-08
2024-01-05 2024-02-02 2024-03-08 2024-04-05 2024-05-03 2024-06-07 2024-07-05 2024-08-02 2024-09-06 2024-10-04 2024-11-01 2024-12-06
2025-01-10 2025-02-07 2025-03-07 2025-04-04 2025-05-02 2025-06-06 2025-07-03 2025-08-01 2025-09-05 2025-11-20 2025-12-16""".split()

def sessions_of(cal, dates):
    """each announcement date mapped to the first session on or after it (Good Friday releases trade the next session)."""
    out = set()
    for a in dates:
        s = next((d for d in cal if d >= a), None)
        if s and a >= cal[0]: out.add(s)
    return out

def beta(rs, rm, n=120):
    """OLS beta of the last n paired returns; None if short."""
    if len(rs) < n or len(rm) < n: return None
    x, y = rm[-n:], rs[-n:]; v = statistics.variance(x)
    return statistics.covariance(x, y) / v if v else None

def trade(A, i, slip):
    """buy close i, sell close i+1."""
    e = A["c"][i] * (1 + slip / 100); x = A["c"][i + 1] * (1 - slip / 100); p = (x / e - 1) * 100
    return {"t": A["t"][i], "te": A["t"][i + 1], "t_exit": A["t"][i + 1], "pnl_pct": p, "R": p / 2, "held": 1, "side": "long", "rule": "macro"}

def welch(a, b):
    return (statistics.fmean(a) - statistics.fmean(b)) / (statistics.variance(a) / len(a) + statistics.variance(b) / len(b)) ** .5

def main():
    import lab, sweep, challenger, research
    import portfolio_test as PT
    import lab_filteraudit as FA
    from lab_52wh import row
    from lab_stmom import NON_STOCKS
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); PT.gate_ok = challenger.gate2
    stocks = sorted(s for s in AS if s not in NON_STOCKS); PORT = challenger.DEF_PORT
    spy = sweep.build(raw["SPY"]); cal = spy["t"]; SI = {d: i for i, d in enumerate(cal)}
    sret = {cal[i]: spy["c"][i] / spy["c"][i - 1] - 1 for i in range(1, len(cal))}
    kinds = {"CPI": sessions_of(cal, CPI), "jobs": sessions_of(cal, JOBS), "FOMC": sessions_of(cal, FOMC)}
    ALL = set().union(*kinds.values())
    days = [d for d in cal if "2021-01-01" <= d <= END]
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    R = {s: [(A["t"][i], A["c"][i] / A["c"][i - 1] - 1) for i in range(1, len(A["t"]))] for s, A in AS.items() if s in stocks}
    B = {}  # day d -> {stock: beta using returns up to the session before d}
    for s in stocks:
        rs, rm = [], []
        for d, r in R[s]:
            if d >= "2021-01-01":
                b = beta(rs, rm)
                if b is not None and d <= END: B.setdefault(d, {})[s] = b
            if d in sret: rs.append(r); rm.append(sret[d])
    ret = {s: dict(R[s]) for s in stocks}

    print("-- A. daily close-to-close return, 2021-2025, announcement vs other sessions (bp, before costs)")
    def series(d):
        names = [s for s in B.get(d, {}) if d in ret[s]]
        if len(names) < 40: return None
        o = sorted(names, key=lambda s: B[d][s]); q = len(o) // 5
        m = lambda L: statistics.fmean(ret[s][d] for s in L) * 1e4
        return {"SPY": sret[d] * 1e4, "EW stocks": m(names), "high-beta fifth": m(o[-q:]), "low-beta fifth": m(o[:q]), "high minus low": m(o[-q:]) - m(o[:q])}
    X = {d: x for d in days if (x := series(d))}
    print("sessions", len(X), "announcement", sum(d in ALL for d in X), {k: sum(d in v for d in X) for k, v in kinds.items()})
    for k in next(iter(X.values())):
        a = [X[d][k] for d in X if d in ALL]; o = [X[d][k] for d in X if d not in ALL]
        ys = " ".join(f"{y}:{statistics.fmean(X[d][k] for d in X if d in ALL and d[:4] == y):+.0f}/{statistics.fmean(X[d][k] for d in X if d not in ALL and d[:4] == y):+.0f}" for y in ("2021", "2022", "2023", "2024", "2025"))
        print(f"  {k:16} ann {statistics.fmean(a):+6.1f} other {statistics.fmean(o):+6.1f} t={welch(a, o):+.2f} | {ys}")
    for n, v in kinds.items():
        print(f"  {n:5} only: " + "  ".join(f"{k} {statistics.fmean(X[d][k] for d in X if d in v):+.1f}" for k in next(iter(X.values()))))

    def book(when, pick, n=12, slip=0.05, gated=False):
        out = []
        for d in sorted(when):
            if d not in SI or d not in B or not ("2021-01-01" <= d <= END): continue
            p = cal[SI[d] - 1]
            if gated and not PT.gate_ok(ctx, p, "long", "spy200"): continue
            c = [(s, IX[s][p]) for s in B[d] if p in IX[s] and IX[s][p] + 1 < len(AS[s]["t"]) and AS[s]["t"][IX[s][p] + 1] == d]
            for rank, (s, i) in enumerate(pick(d, c)[:n]):
                out.append(dict(trade(AS[s], i, slip), sym=s, score=n - rank))
        return out
    hi = lambda d, c: sorted(c, key=lambda x: -B[d][x[0]])
    lo = lambda d, c: sorted(c, key=lambda x: B[d][x[0]])
    def rnd(seed):
        rng = random.Random(seed)
        return lambda d, c: rng.sample(c, len(c))
    def show(name, T, port=PORT):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T): print(f"{name:42} n={len(T)} too few trades: not reported"); return
        P = row(name, T, port, "2025-01-01")
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20: row("   " + lbl, Q, port, "2025-01-01")
        return P

    live = [t for t in challenger.live_like(AS, ctx) if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    print("\n-- B. one-day sleeves (L12 = 2025)")
    show("CHAMPION (live tilt)", live)
    P = book(ALL, hi)
    show("P  high beta, all A days (primary)", P)
    show("V1 same, SPY>200d only", book(ALL, hi, gated=True))
    show("V2 low beta, all A days", book(ALL, lo))
    for n, v in kinds.items(): show(f"V3 high beta, {n} days only", book(v, hi))
    show("V4 P at 12 new per day", P and book(ALL, hi), dict(PORT, per_day=12))
    show("P with zero slippage", book(ALL, hi, slip=0.0))
    show("CHAMPION + P (shared 12 slots)", live + P)
    spyT = [dict(trade(spy, SI[d] - 1, 0.01), sym="SPY", score=1) for d in sorted(ALL) if "2021-01-01" <= d <= END]
    show("V5 SPY 100%, A days (0.01% slip)", spyT, dict(size_pct=100, max_pos=1, per_day=1))
    real = lab.portfolio(P, **PORT)
    other = [d for d in X if d not in ALL]; k = sum(d in X for d in ALL)
    res = [lab.portfolio(book(random.Random(s).sample(other, k), hi), **PORT) for s in range(300)]
    pct = lambda key, rs: sum(real[key] > r[key] for r in rs) / len(rs) * 100
    print(f"  placebo days (300 x {k} random non-A days, same high-beta rule): PF {real['pf_pct']} beats {pct('pf_pct', res):.0f}% (median {statistics.median(r['pf_pct'] for r in res):.2f}), "
          f"ret {real['ret_pct']} beats {pct('ret_pct', res):.0f}% (median {statistics.median(r['ret_pct'] for r in res):.1f})")
    res = [lab.portfolio(book(ALL, rnd(s)), **PORT) for s in range(300)]
    print(f"  placebo names (300 x random stocks on A days): PF beats {pct('pf_pct', res):.0f}% (median {statistics.median(r['pf_pct'] for r in res):.2f}), ret beats {pct('ret_pct', res):.0f}% (median {statistics.median(r['ret_pct'] for r in res):.1f})")

    print("\n-- C. champion signals split by announcement timing (flat size)")
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t_exit"][:10] <= END]
    full = show("all champion signals", flat)
    off = lambda t, k: cal[SI[t["t"][:10]] + k]
    for nm, f in (("next session is an A day", lambda t: off(t, 1) in ALL), ("A day within next 3 sessions", lambda t: any(off(t, k) in ALL for k in (1, 2, 3))),
                  ("entry day is an A day", lambda t: t["t"][:10] in ALL), ("no A day in next 3", lambda t: not any(off(t, k) in ALL for k in (1, 2, 3)))):
        Q = [t for t in flat if f(t)]
        S = show(nm, Q)
        if S:
            res = [lab.portfolio(random.Random(s).sample(flat, len(Q)), **PORT) for s in range(500)]
            print(f"      all signals n={len(Q)} avg {statistics.fmean(t['pnl_pct'] for t in Q):+.2f}% | vs 500 random thinnings: PF beats {sum(S['pf_pct'] > r['pf_pct'] for r in res) / 5:.0f}%, ret beats {sum(S['ret_pct'] > r['ret_pct'] for r in res) / 5:.0f}%")

def near(cal, SI, d, A, k):
    """True if any of the k sessions after d is in A (scheduled in advance, so known at d)."""
    return any(x in A for x in cal[SI[d] + 1:SI[d] + 1 + k])

def followup():
    """Added after section C (so NOT pre-registered): size down / skip champion entries that have an A day just ahead."""
    import lab, sweep, challenger, research
    import portfolio_test as PT
    import lab_filteraudit as FA
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; PORT = challenger.DEF_PORT
    cal = sweep.build(lab.load_bars()["SPY"])["t"]; SI = {d: i for i, d in enumerate(cal)}
    kinds = {"CPI": sessions_of(cal, CPI), "jobs": sessions_of(cal, JOBS), "FOMC": sessions_of(cal, FOMC)}
    ALL = set().union(*kinds.values())
    keep = lambda T: [t for t in T if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    live, flat = keep(challenger.live_like(AS, ctx)), keep(challenger.live_like(AS, ctx, tilt=False))
    mult = [(t["pnl_pct"] / f["pnl_pct"] if f["pnl_pct"] else 1.0) for t, f in zip(live, flat)]
    def tilt(A, k, hi=1.25, lo=0.75):
        out = []
        for m, f in zip(mult, flat):
            m = min(1.5, max(0.5, m * (lo if near(cal, SI, f["t"][:10], A, k) else hi)))
            out.append(dict(f, pnl_pct=f["pnl_pct"] * m, R=f["R"] * m, w=m))
        return out
    def line(name, T):
        P = lab.portfolio(T, **PORT); tt = P["trades"]
        pf = lambda a, b: research.stat(FA.span(tt, a, b))["pf_pct"] if FA.span(tt, a, b) else None
        w = statistics.fmean(t.get("w", 1.0) for t in tt)
        print(f"  {name:34} n={P['n']} PF={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']} sh={P['sharpe']} w={w:.3f} 21-23={pf('2021', '2023')} 24-25={pf('2024', '2025')} | "
              + " ".join(f"{y}:{pf(y, y)}" for y in ("2021", "2022", "2023", "2024", "2025")))
        return P
    print("-- D. on the champion (live tilt)")
    line("CHAMPION (live tilt)", live)
    P = line("size 0.75 if A in next 3, else 1.25", tilt(ALL, 3))
    line("skip if A in next 3", [t for t in live if not near(cal, SI, t["t"][:10], ALL, 3)])
    for k in (1, 2, 4, 5): line(f"   neighbour next {k}", tilt(ALL, k))
    for n, v in kinds.items(): line(f"   {n} only, next 3", tilt(v, 3))
    res = []
    for off in [x for x in range(-12, 13) if abs(x) >= 3]:   # placebo calendars: same spacing, moved by off sessions
        A = {cal[SI[a] + off] for a in ALL if 0 <= SI[a] + off < len(cal)}
        res.append(lab.portfolio(tilt(A, 3), **PORT))
    print(f"  placebo {len(res)} shifted calendars: PF {P['pf_pct']} beats {sum(P['pf_pct'] > r['pf_pct'] for r in res)}/{len(res)}, ret {P['ret_pct']} beats {sum(P['ret_pct'] > r['ret_pct'] for r in res)}/{len(res)}")
    days = sorted({t["t"][:10] for t in flat}); on = sum(near(cal, SI, d, ALL, 3) for d in days); res = []
    for s in range(1000):
        flag = set(random.Random(s).sample(days, on)); T = []
        for m, f in zip(mult, flat):
            m = min(1.5, max(0.5, m * (0.75 if f["t"][:10] in flag else 1.25)))
            T.append(dict(f, pnl_pct=f["pnl_pct"] * m, R=f["R"] * m))
        res.append(lab.portfolio(T, **PORT))
    print(f"  placebo 1000 entry-day shuffles ({on}/{len(days)} days flagged): PF beats {sum(P['pf_pct'] > r['pf_pct'] for r in res) / 10:.1f}%, ret beats {sum(P['ret_pct'] > r['ret_pct'] for r in res) / 10:.1f}%")
    print("  by year, flat trade averages (flagged / not):")
    for y in ("2021", "2022", "2023", "2024", "2025"):
        a = [t["pnl_pct"] for t in flat if t["t"][:4] == y and near(cal, SI, t["t"][:10], ALL, 3)]
        b = [t["pnl_pct"] for t in flat if t["t"][:4] == y and not near(cal, SI, t["t"][:10], ALL, 3)]
        print(f"    {y}: {len(a):3} {statistics.fmean(a) if a else 0:+.2f}%  / {len(b):3} {statistics.fmean(b) if b else 0:+.2f}%")

if __name__ == "__main__":
    main()
    followup()
