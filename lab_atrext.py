"""Lab run 215: ATR-EXTENSION continuation: buy the FIRST close K ATRs above the 50d average and hold for months (web idea,
https://backtest.substack.com/p/does-atr-extension-predict-a-reversal). Backtest only.
Close-only on both samples so the rule is identical: ATR = RATIO x Wilder mean of |close change| (RATIO = median true ATR14 /
close-only mean on the price cache). No stop, time exit after H sessions, 0.05% slip per side.
Samples: S&P 500 end-2015 members 1990-2015 (see lab_oos_sp500.py for the download) and the price cache 2021-25 (2026 sealed).
Protocol, fixed before the first run: 8 variants (K 3/4/5/6 x H 60/120). Pick on 1990-2002 by mean EXCESS over all uptrend
stocks bought the same day; confirm on 2003-2015 and on the cache 2021-25 (early 2021-23 / late 2024-25).
    python3 lab_atrext.py DATA"""
import random, statistics, sys
from collections import defaultdict
import lab, sweep, challenger, research
import portfolio_test as PT
from sweep import sma_arr, SLIP
from lab_oos import atr_proxy

KS, HS = (3, 4, 5, 6), (60, 120)

def build(dates, c, ratio):
    return {"t": dates, "c": c, "atr": atr_proxy(c, ratio), "s50": sma_arr(c, 50), "s200": sma_arr(c, 200)}

def above(A, i, k):
    return A["atr"][i] is not None and A["s50"][i] is not None and A["c"][i] - A["s50"][i] >= k * A["atr"][i]

def uptrend(A, i):
    return A["s200"][i] is not None and A["c"][i] > A["s50"][i] > A["s200"][i]

def fwd(A, i, H):
    """net % return buying the close of i and selling the close H sessions later; None if the horizon is not complete."""
    if i + H >= len(A["c"]): return None
    return (A["c"][i + H] * (1 - SLIP / 100) / (A["c"][i] * (1 + SLIP / 100)) - 1) * 100

def signals(AS, k, H):
    """first close at or above SMA50 + k ATR (previous close below it) while SMA200 exists."""
    out = []
    for sym, A in AS.items():
        for i in range(210, len(A["c"]) - H):
            if above(A, i, k) and not above(A, i - 1, k):
                out.append({"sym": sym, "i": i, "t": A["t"][i], "te": A["t"][i + H], "t_exit": A["t"][i + H], "pnl_pct": fwd(A, i, H),
                            "side": "long", "score": A["c"][i] / A["c"][i - 126] - 1})
                out[-1]["R"] = out[-1]["pnl_pct"] / 10        # research.stat counts wins on R
    return out

def day_means(AS, H, elig):
    tot = defaultdict(lambda: [0.0, 0])
    for A in AS.values():
        for i in range(210, len(A["c"]) - H):
            if elig(A, i):
                v = tot[A["t"][i]]; v[0] += fwd(A, i, H); v[1] += 1
    return {d: s / n for d, (s, n) in tot.items() if n >= 5}

def span(T, a, b): return [t for t in T if a <= t["t"][:4] <= b]

def month_boot(T, key, draws=1000, seed=215):
    """90% interval of the mean, resampling whole entry months."""
    m = defaultdict(list)
    for t in T: m[t["t"][:7]].append(t[key])
    g = list(m.values()); rnd = random.Random(seed); out = []
    for _ in range(draws):
        p = [x for _ in g for x in rnd.choice(g)]; out.append(sum(p) / len(p))
    out.sort(); return out[int(.05 * draws)], out[int(.95 * draws)]

def desc(T):
    if not T: return "n=0"
    s = research.stat(T); ex = [t["ex"] for t in T]; lo, hi = month_boot(T, "ex")
    return (f"n={len(T):5} win={s['win']:5} PF={s['pf_pct']:5} avg={statistics.mean(t['pnl_pct'] for t in T):+6.2f} "
            f"excess={statistics.mean(ex):+6.2f} [{lo:+.2f},{hi:+.2f}] med_ex={statistics.median(ex):+.2f}")

def with_excess(T, D):
    return [dict(t, ex=t["pnl_pct"] - D[t["t"]]) for t in T if t["t"] in D]

def mtm(AS, taken, size=0.10):
    """A trade may carry its own "size" (share of equity)."""
    px = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = sorted({d for A in AS.values() for d in A["t"]})
    ent = defaultdict(list)
    for t in taken: ent[t["t"]].append(t)
    cash, open_, last, peak, mdd, eq = 100.0, [], {}, 100.0, 0.0, 100.0
    for d in days:
        for p in open_: last[p["sym"]] = px[p["sym"]].get(d, last[p["sym"]])
        keep = []
        for p in open_:
            if d >= p["t_exit"]: cash += p["stake"] * (1 + p["pnl_pct"] / 100)
            else: keep.append(p)
        open_ = keep
        eq = cash + sum(p["stake"] * last[p["sym"]] / p["entry"] for p in open_)
        for t in ent.get(d, []):
            stake = t.get("size", size) * eq; cash -= stake; last[t["sym"]] = px[t["sym"]][d]
            open_.append(dict(t, stake=stake, entry=px[t["sym"]][d]))
        peak = max(peak, eq); mdd = max(mdd, (peak - eq) / peak * 100)
    return round(eq - 100, 1), round(mdd, 1)

def port(AS, T, name, max_pos=12):
    P = lab.portfolio(T, size_pct=10, max_pos=max_pos, per_day=4); tt = P["trades"]
    ys = {y: research.stat(span(tt, y, y))["pf_pct"] for y in sorted({t["t"][:4] for t in tt})}
    extra = "" if AS is None else " mtm ret=%s dd=%s" % mtm(AS, tt)
    print(f"{name:34} n={P['n']:5} win={P['win']:5} PF={P['pf_pct']:5} ret={P['ret_pct']:7} dd={P['mdd']:5}{extra} | {ys}", flush=True)
    return P

def ratio_from_cache():
    AS, _ = sweep.load_all(); v = []
    for A in AS.values():
        p = atr_proxy(A["c"], 1.0)
        v += [A["atr"][i] / p[i] for i in range(20, len(p)) if p[i] and A["atr"][i]]
    return statistics.median(v)

def placebo(U, T, H, seeds=20):
    """same entry days and counts as T, stocks drawn at random from that day's uptrend names (no extension needed):
    portfolio return % and daily-marked drawdown % of each draw."""
    pool = defaultdict(list)
    need = {t["t"] for t in T}
    for sym, A in U.items():
        for i in range(210, len(A["c"]) - H):
            if A["t"][i] in need and uptrend(A, i): pool[A["t"][i]].append((sym, i))
    n = defaultdict(int)
    for t in T: n[t["t"]] += 1
    out = []
    for seed in range(seeds):
        rnd = random.Random(seed); X = []
        for d in sorted(n):
            for sym, i in rnd.sample(pool[d], min(n[d], len(pool[d]))):
                A = U[sym]
                X.append({"sym": sym, "t": d, "t_exit": A["t"][i + H], "pnl_pct": fwd(A, i, H), "R": fwd(A, i, H) / 10,
                          "side": "long", "score": rnd.random()})
        P = lab.portfolio(X, size_pct=10, max_pos=12, per_day=4)
        out.append((P["pf_pct"], P["ret_pct"]) + mtm(U, P["trades"]))
    return out

def show_placebo(name, U, T, H):
    real = lab.portfolio(T, size_pct=10, max_pos=12, per_day=4); r = (real["pf_pct"], real["ret_pct"]) + mtm(U, real["trades"])
    D = placebo(U, T, H)
    for j, lbl in enumerate(("PF", "closed ret %", "mtm ret %", "mtm dd %")):
        v = sorted(x[j] for x in D)
        print(f"  {name} {lbl:12} real={r[j]:9} random median={statistics.median(v):9.1f} range {v[0]}..{v[-1]}  real beats {sum(r[j] > x for x in v)}/{len(v)}")

def decompose(name, U, T, H):
    """split the sleeve into its two parts: momentum ranking without the breakout, and the breakout without the ranking."""
    need = defaultdict(int)
    for t in T: need[t["t"]] += 1
    X = []
    for sym, A in U.items():
        for i in range(210, len(A["c"]) - H):
            if A["t"][i] in need and uptrend(A, i):
                X.append({"sym": sym, "t": A["t"][i], "t_exit": A["t"][i + H], "pnl_pct": fwd(A, i, H), "R": fwd(A, i, H) / 10,
                          "side": "long", "score": A["c"][i] / A["c"][i - 126] - 1})
    def line(lbl, P): print(f"  {name} {lbl:44} PF={P['pf_pct']:5} mtm ret/dd = {mtm(U, P['trades'])}")
    kw = dict(size_pct=10, max_pos=12, per_day=4)
    line("breakout + momentum rank (the sleeve)", lab.portfolio(T, **kw))
    line("momentum rank only, same days, no breakout", lab.portfolio(X, **kw))
    res = []
    for seed in range(20):
        rnd = random.Random(seed)
        P = lab.portfolio([dict(t, score=rnd.random()) for t in T], **kw); res.append((P["pf_pct"],) + mtm(U, P["trades"]))
    med = lambda j: round(statistics.median(x[j] for x in res), 2)
    print(f"  {name} {'breakout, random rank (median of 20)':44} PF={med(0):5} mtm ret/dd = ({med(1)}, {med(2)})")

def main(data):
    import lab_oos_sp500 as L
    ratio = ratio_from_cache(); print("ATR ratio (true / close-only):", round(ratio, 3))
    closes, sectors, idays, ic = L.load(data)
    LONG = {s: build(d, c, ratio) for s, (d, c) in closes.items() if len(c) > 400}
    AS, ctx = sweep.load_all()
    cut = lambda A: sum(d <= "2025-12-31" for d in A["t"])
    CACHE = {s: build(A["t"][:cut(A)], A["c"][:cut(A)], ratio) for s, A in AS.items()}
    print("long symbols", len(LONG), "cache symbols", len(CACHE))

    def evaluate(U, k, H, lo, D):
        return with_excess([t for t in signals(U, k, H) if t["t"] >= lo], D[H])

    DL = {H: day_means(LONG, H, uptrend) for H in HS}
    DC = {H: day_means(CACHE, H, uptrend) for H in HS}
    res = {}
    for name, U, D, periods in (("LONG 1990-2015", LONG, DL, (("1990-2002", "1990", "2002"), ("2003-2015", "2003", "2015"))),
                                ("CACHE 2021-25", CACHE, DC, (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")))):
        print(f"\n== {name}: per signal; excess = minus mean of all uptrend stocks bought the same day (month bootstrap 90%)")
        for k in KS:
            for H in HS:
                T = evaluate(U, k, H, "1990" if U is LONG else "2021", D); res[name, k, H] = T
                for p, a, b in periods: print(f"  K={k} H={H:3} {p:9} {desc(span(T, a, b))}")
    early = {(k, H): statistics.mean(t["ex"] for t in span(res["LONG 1990-2015", k, H], "1990", "2002")) for k in KS for H in HS}
    k, H = max(early, key=early.get)
    print("\nPICK on 1990-2002 excess:", (k, H), {x: round(v, 2) for x, v in early.items()})

    T = res["LONG 1990-2015", k, H]
    print("\nlong sample, picked rule by year (avg % / excess):")
    print("  " + " ".join(f"{y}:{statistics.mean(t['pnl_pct'] for t in v):+.1f}/{statistics.mean(t['ex'] for t in v):+.1f}"
                          for y in map(str, range(1990, 2016)) if (v := span(T, y, y))))
    gate = lab.sma_flags([{"t": d, "c": c} for d, c in zip(idays, ic)], 200)
    print("with index > SMA200 gate:", desc([t for t in T if gate.get(t["t"])]))
    print("index <= SMA200         :", desc([t for t in T if not gate.get(t["t"], True)]))

    print("\n== portfolio 10% x 12, 4/day, ranked by 126d momentum")
    port(LONG, T, "long sample sleeve")
    C = res["CACHE 2021-25", k, H]
    port(CACHE, C, "cache sleeve (picked)")
    champ = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] <= "2025"]
    port(None, champ, "champion")
    Pc = lab.portfolio(champ, **challenger.DEF_PORT)["trades"]
    print("champion mtm ret=%s dd=%s" % mtm(CACHE, [t for t in Pc if t["t"] in CACHE[t["sym"]]["t"]]))
    port(None, champ + [dict(t, score=t["score"] - 1000) for t in C], "champion + sleeve, shared 12 slots")
    Ps = lab.portfolio(C, size_pct=10, max_pos=12, per_day=4)["trades"]
    mon = lambda X: {m: sum(t["pnl_pct"] * 0.1 for t in X if t["t_exit"][:7] == m) for m in
                     [f"{y}-{mm:02}" for y in range(2021, 2026) for mm in range(1, 13)]}
    a, b = mon(Pc), mon(Ps)
    for sz in (0.05, 0.025):
        print("champion (10%%) + sleeve own slots %s per trade: mtm ret/dd = %s" %
              (sz, mtm(CACHE, [t for t in Pc if t["t"] in CACHE[t["sym"]]["t"]] + [dict(t, size=sz) for t in Ps])))
    print("\n== random-pick control (same days, uptrend stocks, 20 draws)")
    show_placebo("long ", LONG, T, H); show_placebo("cache", CACHE, C, H)
    print("\n== decomposition")
    decompose("long ", LONG, T, H); decompose("cache", CACHE, C, H)
    print("monthly P&L correlation champion vs sleeve (by exit month):", round(statistics.correlation(list(a.values()), list(b.values())), 2))

if __name__ == "__main__":
    main(sys.argv[1])
