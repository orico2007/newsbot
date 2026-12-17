"""Lab run 242 (2026-12-17): RELATIVE SIGNED JUMP / "good minus bad volatility" (Bollerslev, Li & Zhao, JFQA 2020; web idea;
grep of the log for semivariance / signed jump / signed variation found nothing; run 49 only split 60d down/up deviation at 1.0).
RSJ = (sum of squared up returns - sum of squared down returns) / sum of squared returns. The paper builds it from intraday
data and reports that HIGH RSJ is followed by LOWER next-week returns; here it is a DAILY-BAR proxy, so an unverified translation.
Rules fixed before the first run:
 A  cross-section, weekly, fifths by RSJ over 5 and 20 days; next week's return, low fifth minus high fifth. Controls: the same
    sort on the plain w-day return, and RSJ thirds inside return fifths. On the cache and on S&P 500 closes 1990-2015.
 B  sleeve: at the week's last close buy the lowest-RSJ fifth, SPY>200d, sell at next week's last close, stop 4 ATR; three
    variants (w=5 with close>SMA200, w=5 without, w=20 with). 10% x 12, 4/day.
 C  champion dips: skip top / bottom half of RSJ (5 and 20 days), pick on 2021-23, confirm 2024-25, then a 1.25x/0.75x tilt.
Backtest only. Usage: python3 lab_rsj.py [DIR with SP500*.rda, see lab_oos_sp500.py]"""
import datetime, random, statistics, sys
import lab, sweep, challenger
import portfolio_test as PT
from sweep import SLIP
from lab_52wh import row

STOP = 4.0

def rsj(c, i, w):
    """relative signed jump of the w daily returns ending at bar i, in [-1, 1]; None without history or movement."""
    if i is None or i < w: return None
    r = [c[j] / c[j - 1] - 1 for j in range(i - w + 1, i + 1)]
    tot = sum(x * x for x in r)
    return None if tot <= 0 else (sum(x * x for x in r if x > 0) - sum(x * x for x in r if x < 0)) / tot

def week_ends(dates):
    """indices of each ISO week's last session."""
    out, key = [], None
    for i, d in enumerate(dates):
        k = datetime.date.fromisoformat(d[:10]).isocalendar()[:2]
        if k != key: out.append((k, i)); key = k
        else: out[-1] = (k, i)
    return out

def panel(closes, w, start="1990-01-01"):
    """week -> [(rsj, w-day return, next week's return)] over all stocks."""
    P = {}
    for dates, c in closes.values():
        E = week_ends(dates)
        for (k, i), (_, j) in zip(E, E[1:]):
            if dates[i] < start: continue
            x = rsj(c, i, w)
            if x is None: continue
            P.setdefault(k, []).append((x, c[i] / c[i - w] - 1, c[j] / c[i] - 1))
    return P

def spread(rows, key, frac=5):
    """mean next return of the lowest 1/frac by key minus that of the highest."""
    s = sorted(rows, key=lambda r: r[key]); n = len(s) // frac
    return sum(r[2] for r in s[:n]) / n - sum(r[2] for r in s[-n:]) / n

def inside_return(rows):
    """RSJ low third minus high third within each return fifth, averaged (separates RSJ from plain reversal)."""
    s = sorted(rows, key=lambda r: r[1]); n = len(s) // 5
    return sum(spread(s[q * n:(q + 1) * n], 0, 3) for q in range(5)) / 5

def tstat(x):
    return statistics.mean(x) / (statistics.stdev(x) / len(x) ** .5) if len(x) > 2 else 0

def cross(closes, spans, label):
    print(f"\n=== A. next-week spread, {label}: % per week (t)")
    for w in (5, 20):
        P = panel(closes, w)
        P = {k: v for k, v in P.items() if len(v) >= 50}
        for nm, f in (("RSJ low-high", lambda v: spread(v, 0)), ("return losers-winners", lambda v: spread(v, 1)),
                      ("RSJ low-high inside return fifths", inside_return)):
            S = {k: f(v) for k, v in P.items()}
            out = []
            for a, b in spans + [(spans[0][0], spans[-1][1])]:
                x = [y for k, y in S.items() if a <= k[0] <= b]
                if x: out.append(f"{a}-{b}: {100 * statistics.mean(x):+.3f} ({tstat(x):+.1f}, {len(x)}w)")
            print(f"  w={w:2} {nm:34} " + " | ".join(out))

def trade(A, i, j, stop_k=STOP):
    """buy at bar i's close, sell at bar j's close unless the stop is hit first (gaps fill at the open)."""
    atr = A["atr"][i]
    if not atr: return None
    entry = A["c"][i] * (1 + SLIP / 100); stop = entry - stop_k * atr; px, k = A["c"][j], j
    for m in range(i + 1, j + 1):
        if A["o"][m] <= stop: px, k = A["o"][m], m; break
        if A["l"][m] <= stop: px, k = stop, m; break
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "te": A["t"][k], "t_exit": A["t"][k], "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": k - i}

def candidates(AS, ctx, w):
    """every SPY-gate-on stock-week with its RSJ quantile rank (0 = lowest) and simulated trade."""
    weeks = {}
    for s, A in AS.items():
        E = week_ends(A["t"])
        # the newest week in the cache may be unfinished, so it cannot close a trade
        if E and datetime.date.fromisoformat(A["t"][E[-1][1]][:10]).weekday() < 4: E = E[:-1]
        for (k, i), (_, j) in zip(E, E[1:]):
            if i < 205: continue
            x = rsj(A["c"], i, w)
            if x is None: continue
            weeks.setdefault(k, []).append((x, s, i, j))
    out = []
    for k, v in sorted(weeks.items()):
        if len(v) < 50: continue
        v.sort()
        for n, (x, s, i, j) in enumerate(v):
            A = AS[s]
            if not PT.gate_ok(ctx, A["t"][i], "long", "spy200"): continue
            r = trade(A, i, j)
            if not r: continue
            # score far below the champion's so that in a shared book the champion's signals get the slots first
            r.update(sym=s, side="long", rule="rsj", score=-x - 1e6, q=n / len(v), up=A["c"][i] > A["s200"][i], wk=k)
            out.append(r)
    return out

def placebo(S, pool, kw, runs=500):
    num = {}
    for t in S: num[t["wk"]] = num.get(t["wk"], 0) + 1
    real = lab.portfolio(S, **kw); res = []
    for n in range(runs):
        rng = random.Random(n)
        Q = [dict(t, score=rng.random()) for k, m in sorted(num.items()) for t in rng.sample(pool[k], min(m, len(pool[k])))]
        x = lab.portfolio(Q, **kw); res.append((x["pf_pct"], x["ret_pct"]))
    print(f"  placebo: PF {real['pf_pct']} beats {100 * sum(real['pf_pct'] > a for a, _ in res) / runs:.0f}% (median {sorted(a for a, _ in res)[runs // 2]}) | "
          f"return {real['ret_pct']} beats {100 * sum(real['ret_pct'] > b for _, b in res) / runs:.0f}% (median {sorted(b for _, b in res)[runs // 2]})")

def main(data=None):
    from lab_smallacct import simulate, stats
    from lab_retrace import tilt
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    print("data through", last, "| stocks", len(AS))
    closes = {s: ([d[:10] for d in A["t"]], A["c"]) for s, A in AS.items()}
    cross(closes, [(2021, 2023), (2024, 2025), (2026, 2026)], "cache")
    if data:
        import lab_oos_sp500
        long_closes = lab_oos_sp500.load(data)[0]
        cross(long_closes, [(1990, 1999), (2000, 2009), (2010, 2015)], "S&P 500 1990-2015")

    live = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    print("\n=== B. sleeve")
    row("CHAMPION (tilted)", live, kw, cut)
    px = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = list(sweep.build(spy)["t"])
    def mtm(name, T):
        r = simulate([dict(t, px=px[t["sym"]][t["t"]]) for t in T], px, days, cash0=1e5, whole=False,
                     size_pct=10, max_pos=12, per_day=4, gross_pct=100); s = stats(r, cut)
        print(f"  mtm {name:28} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in r["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    C = {w: candidates(AS, ctx, w) for w in (5, 20)}
    for nm, w, tr in (("S1 w=5, >SMA200", 5, True), ("S2 w=5, any trend", 5, False), ("S3 w=20, >SMA200", 20, True)):
        pool = {}
        for t in C[w]:
            if t["up"] or not tr: pool.setdefault(t["wk"], []).append(t)
        S = [t for v in pool.values() for t in v if t["q"] < .2]
        row(nm, S, kw, cut); row("  champion + " + nm[:2], live + S, kw, cut)
        placebo(S, pool, kw)
        a = mtm("CHAMPION", live); b = mtm(nm, S); mtm("CHAMPION + " + nm[:2], live + S)
        print("  monthly corr with champion:", round(statistics.correlation(a, b), 2))

    print("\n=== C. conditioner of champion dips")
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, live):
        c, i = AS[t["sym"]]["c"], IX[t["sym"]].get(t["t"][:10])
        v = (rsj(c, i, 5), rsj(c, i, 20))
        if None in v: continue
        F.append(f); T.append(dict(t, _v=v))
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    row("champion, with feature", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = {}
    for n, w in enumerate((5, 20)):
        med = statistics.median(t["_v"][n] for t in T if early(t))
        print(f"  RSJ{w} median of 2021-23 signals: {med:.3f}")
        RULES[f"RSJ{w} keep low half"] = lambda t, n=n, m=med: t["_v"][n] <= m
        RULES[f"RSJ{w} keep high half"] = lambda t, n=n, m=med: t["_v"][n] > m
    E = {}
    for nm, k in RULES.items():
        E[nm] = row("early " + nm, [t for t in T if early(t) and k(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and k(t)], kw, cut)
        row("full  " + nm, [t for t in T if k(t)], kw, cut)
    pick = max(E, key=E.get)
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, RULES[pick])
    row("TILT 1.25/0.75 on early pick", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 3 sleeves + 4 skip rules + 1 tilt = 8 (run242)")

if __name__ == "__main__":
    main(*sys.argv[1:2])
