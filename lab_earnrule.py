"""Lab run 146 (2026-12-05): what do the LIVE earnings rules do to the champion? (own idea; open item from run 114)
Live: bot._earnings_block refuses a swing entry (mean-reversion included) when the report is 0-2 trading days away, and
swing_pass closes a held position when it is 0-1 days away. No backtest models this. Report dates used here:
 REAL  - 2021-2025 dates for 6 stocks (alphaquery.com earnings-history pages); before-open / after-close timing is NOT on
         the pages and is entered from memory.
 PROXY - for every stock, one day per 3-month block: the biggest SPY-relative opening gap x volume surge.  It is chosen with
         hindsight (a real calendar is known in advance) and is biased toward large gaps, earnings or not.
Entries/exits through 2025; 2026 sealed. Backtest only; changes nothing live."""
import random, statistics

END = "2025-12-31"
BLACKOUT, HOLD, STOP = 2, 7, 4.0

REAL = {
    "NVDA": ("amc", "21-02-24 21-05-26 21-08-18 21-11-17 22-02-16 22-05-25 22-08-24 22-11-16 23-02-22 23-05-24 23-08-23 23-11-21 24-02-21 24-05-22 24-08-28 24-11-20 25-02-26 25-05-28 25-08-27 25-11-19"),
    "WFC":  ("bmo", "21-01-15 21-04-14 21-07-14 21-10-14 22-01-14 22-04-14 22-07-15 22-10-14 23-01-13 23-04-14 23-07-14 23-10-13 24-01-12 24-04-12 24-07-12 24-10-11 25-01-15 25-04-11 25-07-15 25-10-14"),
    "AVGO": ("amc", "21-03-04 21-06-03 21-09-02 21-12-09 22-03-03 22-05-26 22-09-01 22-12-08 23-03-02 23-06-01 23-08-31 23-12-07 24-03-07 24-06-12 24-09-05 24-12-12 25-03-06 25-06-05 25-09-04 25-12-11"),
    "TSLA": ("amc", "21-01-27 21-04-26 21-07-26 21-10-20 22-01-26 22-04-20 22-07-20 22-10-19 23-01-25 23-04-19 23-07-19 23-10-18 24-01-24 24-04-23 24-07-23 24-10-23 25-01-29 25-04-22 25-07-23 25-10-22"),
    "DDOG": ("bmo", "21-02-11 21-05-06 21-08-05 21-11-04 22-02-10 22-05-05 22-08-04 22-11-03 23-02-16 23-05-04 23-08-08 23-11-07 24-02-13 24-05-07 24-08-08 24-11-07 25-02-13 25-05-06 25-08-07 25-11-06"),
    "MU":   ("amc", "21-01-07 21-03-31 21-06-30 21-09-28 21-12-20 22-03-29 22-06-30 22-09-29 22-12-21 23-03-28 23-06-28 23-09-27 23-12-20 24-03-20 24-06-26 24-09-25 24-12-18 25-03-20 25-06-25 25-09-23 25-12-17"),
}

def real_reactions(t, timing, dates):
    """session indices that first trade on each report: the report day (before open) or the next session (after close)."""
    out = []
    for d in dates.split():
        d = "20" + d
        j = next((k for k, x in enumerate(t) if (x[:10] >= d if timing == "bmo" else x[:10] > d)), None)
        if j: out.append(j)
    return out

def calendar_day(r, timing):
    """index of the day the calendar lists, from the reaction session r."""
    return r if timing == "bmo" else r - 1

def blocked(i, days):
    """live entry blackout: a listed report 0..BLACKOUT sessions from the entry day."""
    return any(0 <= D - i <= BLACKOUT for D in days)

def capped_hold(i, days, hold=HOLD):
    """sessions the position may be held: the live exit closes it on the day before a listed report (never before i+1)."""
    ahead = [D for D in days if D > i]
    return max(1, min(hold, min(ahead) - 1 - i)) if ahead else hold

def gap_score(o, c, v, i, spy_gap):
    rets = [c[j] / c[j - 1] - 1 for j in range(i - 60, i)]
    sd = statistics.pstdev(rets); av = sum(v[i - 20:i]) / 20
    if not sd or not av: return 0.0
    return abs(o[i] / c[i - 1] - 1 - spy_gap) / sd * v[i] / av

def quarterly_peaks(dates, scores):
    """dates/scores aligned; one index per 3-month block, using the block phase (0,1,2) with the highest mean peak."""
    best = None
    for phase in range(3):
        top = {}
        for i, (d, s) in enumerate(zip(dates, scores)):
            if s is None: continue
            k = (int(d[:4]) * 12 + int(d[5:7]) - 1 - phase) // 3
            if k not in top or s > scores[top[k]]: top[k] = i
        m = statistics.fmean(scores[i] for i in top.values()) if top else 0
        if best is None or m > best[0]: best = (m, sorted(top.values()))
    return best[1]

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    import lab_breadth, lab_sector
    from sweep import sim
    from lab_52wh import row
    AS, ctx = sweep.load_all(); raw_bars = lab.load_bars(); PT.gate_ok = challenger.gate2
    spy = sweep.build(raw_bars["SPY"])
    sg = {spy["t"][i]: spy["o"][i] / spy["c"][i - 1] - 1 for i in range(1, len(spy["c"]))}
    sigs = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    base = [t for t in FA.build(AS, sigs) if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    print("data through", spy["t"][-1][:10], "| champion signals 2021-25:", len(base))

    proxy = {}
    for s, A in AS.items():
        sc = [None if i < 61 or A["t"][i] not in sg else gap_score(A["o"], A["c"], A["v"], i, sg[A["t"][i]]) for i in range(len(A["c"]))]
        proxy[s] = quarterly_peaks(A["t"], sc)
    real = {s: real_reactions(AS[s]["t"], *REAL[s]) for s in REAL if s in AS}

    print("\n-- A. does the proxy find real report reactions? (6 stocks, 2021-25)")
    tot = h0 = h1 = n = 0
    for s, R in real.items():
        P = proxy[s]
        a = sum(r in P for r in R); b = sum(any(abs(r - p) <= 1 for p in P) for r in R)
        print(f"  {s:5} reports {len(R)} exact {a} within 1 day {b}")
        n += len(R); h0 += a; h1 += b
    print(f"  all: exact {100 * h0 / n:.0f}% within one session {100 * h1 / n:.0f}% of {n} (chance for exact is about 1.6%)")

    def apply(trades, react, timing_of, block=True, exit_=True):
        """react: sym -> reaction indices; symbols without dates are left unchanged. Returns (new trades, blocked, cut)."""
        out, B, C = [], [], []
        for t in trades:
            s = t["sym"]; i = IX[s][t["t"]]
            if s not in react: out.append(t); continue
            days = [calendar_day(r, timing_of(s)) for r in react[s]]
            if block and blocked(i, days): B.append(t); continue
            h = capped_hold(i, days) if exit_ else HOLD
            u = t
            if h < HOLD:
                r = sim(AS[s], i, "long", STOP, "prevhl", h)
                if r["te"] != t["te"]:
                    u = dict(t, **r, t_exit=r["te"]); C.append((t, u))
            out.append(u)
        return out, B, C

    avg = lambda x: f"n={len(x):3} avg {statistics.fmean(x):+.2f}% win {100 * sum(v > 0 for v in x) / len(x):.0f}%" if x else "n=  0"
    def show(name, T, tilt=True):
        row(name, challenger.stack3cap(T) if tilt else T, challenger.DEF_PORT, "2025-01-01")
    def detail(label, react, timing_of, trades=base):
        _, B, _ = apply(trades, react, timing_of, block=True, exit_=False)
        _, _, C = apply(trades, react, timing_of)
        print(f"  {label}: refused entries {avg([t['pnl_pct'] for t in B])} | positions closed early {len(C)}: "
              f"as held {avg([a['pnl_pct'] for a, _ in C])} -> with exit {avg([b['pnl_pct'] for _, b in C])}")
        return B, C

    print("\n-- B. REAL dates, only the 6 stocks' champion signals (flat size, no slot limits)")
    sub = [t for t in base if t["sym"] in real]
    tm = lambda s: REAL[s][0]
    kept, B, C = apply(sub, real, tm)
    print("  as backtested:", avg([t["pnl_pct"] for t in sub])); print("  with live rules:", avg([t["pnl_pct"] for t in kept]))
    detail("real", real, tm, sub)
    for t in B: print(f"    refused {t['sym']:5} {t['t'][:10]} would have made {t['pnl_pct']:+.2f}%")
    for a, b in C: print(f"    cut     {a['sym']:5} {a['t'][:10]} held {a['pnl_pct']:+.2f}% (to {a['te'][:10]}) -> {b['pnl_pct']:+.2f}% ({b['te'][:10]})")
    print("  same 6 stocks, PROXY dates instead:")
    prox6 = {s: proxy[s] for s in real}
    detail("proxy", prox6, tm, sub)

    print("\n-- C. full champion portfolio (live size tilt, 10% x 12)")
    show("CHAMPION (no earnings rule)", base)
    show("real dates on 6 stocks, both rules", apply(base, real, tm)[0])
    for timing in ("amc", "bmo"):
        f = lambda s, x=timing: x
        for nm, b, e in (("blackout only", True, False), ("blackout + exit (live)", True, True)):
            show(f"PROXY all stocks, all {timing}, {nm}", apply(base, proxy, f, b, e)[0])
        detail(f"proxy all {timing}", proxy, f)
    print("  flat size:")
    show("CHAMPION flat", base, False)
    show("PROXY amc, live rules, flat", apply(base, proxy, lambda s: "amc")[0], False)

    print("\n-- D. placebo: same number of report days, random phase (live rules, all amc, flat size, 300 draws)")
    def shifted(rng):
        return {s: [r + k for r in v if 0 < r + k < len(AS[s]["c"])] for s, v in proxy.items() for k in [rng.randint(8, 55)]}
    def stats(rng_react):
        T, B, _ = apply(base, rng_react, lambda s: "amc")
        refused = apply(base, rng_react, lambda s: "amc", True, False)[1]
        p = lab.portfolio(T, **challenger.DEF_PORT)
        p["refused_n"] = len(refused); p["refused_avg"] = statistics.fmean([t["pnl_pct"] for t in refused] or [0])
        return p
    real_p = stats(proxy)
    sims = [stats(shifted(random.Random(k))) for k in range(300)]
    for key in ("n", "pf_pct", "ret_pct", "refused_n", "refused_avg"):
        v = sorted(x[key] for x in sims)
        print(f"  {key:11} proxy {real_p[key]:.2f} | random-phase median {v[150]:.2f} (5th {v[15]:.2f}, 95th {v[284]:.2f}) | proxy above {100 * sum(real_p[key] > x for x in v) / 300:.0f}% of draws")

if __name__ == "__main__":
    main()
