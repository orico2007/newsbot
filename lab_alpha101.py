"""Lab run 182 (2026-12-10): Kakushadze "101 Formulaic Alphas" price-volume signals (web idea; sources in data/lab_log.md).
Rules fixed before the first run: alphas #4, #6, #12, #33, #54, #101 with the paper's published signs; each day every single stock
gets a cross-sectional percentile per alpha. PRIMARY = mean of the six percentiles. Sleeve: SPY>200d, buy the best-ranked stocks at
the close (0.05% slip per side), hold 5 sessions, stop 4 ATR, 10% x 12, 4 new per day. Also: each alpha alone, next-open entry,
composite as a skip filter of the live setup, and a random-pick placebo. Entries 2021-2025; 2026 sealed. Backtest only."""
import random, statistics
import lab, sweep, challenger, market
import portfolio_test as PT
import lab_sscore as SS
from sweep import SLIP

START, END, HOLD = "2021-01-01", "2026-01-01", 5
ALPHAS = ("a4", "a6", "a12", "a33", "a54", "a101")

def pct_rank(d):
    """{key: value} -> {key: percentile 0..1}, ties share the average rank."""
    items = sorted(d.items(), key=lambda kv: kv[1]); n = len(items); out = {}; i = 0
    while i < n:
        j = i
        while j + 1 < n and items[j + 1][1] == items[i][1]: j += 1
        for k in range(i, j + 1): out[items[k][0]] = ((i + j) / 2) / (n - 1) if n > 1 else 0.5
        i = j + 1
    return out

def corr(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sx = sum((a - mx) ** 2 for a in x); sy = sum((b - my) ** 2 for b in y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) ** 0.5 if sx > 0 and sy > 0 else None

def raw_alphas(A, i):
    """the five alphas that need only this stock's bars up to and including day i (None = undefined)."""
    o, h, l, c, v = A["o"][i], A["h"][i], A["l"][i], A["c"][i], A["v"][i]
    r6 = corr(A["o"][i - 9:i + 1], A["v"][i - 9:i + 1])
    dv, dc = v - A["v"][i - 1], c - A["c"][i - 1]
    return {"a6": None if r6 is None else -r6,
            "a12": ((dv > 0) - (dv < 0)) * -dc / c,           # scaled by price so stocks are comparable
            "a33": -(1 - o / c),
            "a54": -((l - c) * o ** 5) / ((l - h) * c ** 5) if h > l else None,
            "a101": (c - o) / (h - l + 0.001)}

def scores(AS):
    """{date: {sym: {alpha: percentile, 'comp': mean}}}; every input is known at that day's close."""
    syms = [s for s in AS if s in market.SECTOR_OF and s not in market.SECTORS]
    IX = {s: {d: i for i, d in enumerate(AS[s]["t"])} for s in syms}
    cal = sorted({d for s in syms for d in AS[s]["t"]})
    lowrank = {d: pct_rank({s: AS[s]["l"][IX[s][d]] for s in syms if d in IX[s]}) for d in cal}   # alpha 4's inner rank(low)
    out = {}
    for d in cal:
        if d < "2020-12-01": continue
        raw = {}
        for s in syms:
            i = IX[s].get(d)
            if i is None or i < 20: continue
            r = raw_alphas(AS[s], i)
            win = [lowrank[x].get(s) for x in AS[s]["t"][i - 8:i + 1]]
            if None not in win:
                below = sum(w < win[-1] for w in win); same = sum(w == win[-1] for w in win)
                r["a4"] = -(below + (same - 1) / 2) / 8
            if all(r.get(k) is not None for k in ALPHAS): raw[s] = r
        if len(raw) < 20: continue
        P = {k: pct_rank({s: raw[s][k] for s in raw}) for k in ALPHAS}
        out[d] = {s: dict({k: P[k][s] for k in ALPHAS}, comp=sum(P[k][s] for k in ALPHAS) / len(ALPHAS)) for s in raw}
    return out

def mk(A, i, nextopen=False, hold=HOLD, stop_k=4.0):
    n = len(A["c"]); atr = A["atr"][i]
    if not atr or i + hold >= n: return None
    entry = (A["o"][i + 1] if nextopen else A["c"][i]) * (1 + SLIP / 100); stop = entry - stop_k * atr
    px, je = None, i + hold
    for j in range(i + 1, i + hold + 1):
        if A["o"][j] <= stop and not (nextopen and j == i + 1): px, je = A["o"][j], j; break
        if A["l"][j] <= stop: px, je = stop, j; break
    if px is None: px = A["c"][je]
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "t_exit": A["t"][je], "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": je - i}

def candidates(AS, ctx, S, nextopen=False):
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}; out = []
    for d, L in sorted(S.items()):
        if not (START <= d < END) or not challenger.gate2(ctx, d, "long", "spy200"): continue
        for s, sc in L.items():
            r = mk(AS[s], IX[s][d], nextopen)
            if r: r.update(sym=s, side="long", sc=sc); out.append(r)
    return out

def ranked(C, key):
    return [dict(t, score=t["sc"][key]) for t in C]

def excess(AS, S, key, top=4, hold=HOLD):
    """per year: mean (top picks' forward close-to-close return - universe mean), in %, all days (no gate, no costs), and a
    t statistic using one observation per `hold` days to allow for overlap."""
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}; ser = []
    for d, L in sorted(S.items()):
        if not (START <= d < END): continue
        f = {s: (AS[s]["c"][IX[s][d] + hold] / AS[s]["c"][IX[s][d]] - 1) * 100 for s in L if IX[s][d] + hold < len(AS[s]["c"])}
        if len(f) < 20: continue
        best = sorted(f, key=lambda s: -L[s][key])[:top]
        ser.append((d, sum(f[s] for s in best) / len(best) - sum(f.values()) / len(f)))
    by = {y: round(statistics.mean(x for d, x in ser if d[:4] == y), 3) for y in sorted({d[:4] for d, _ in ser})}
    x = [v for _, v in ser]
    return round(statistics.mean(x), 3), round(statistics.mean(x) / (statistics.stdev(x) / (len(x) / hold) ** 0.5), 2), by

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    S = scores(AS); C = candidates(AS, ctx, S)
    print("score days", len(S), "candidate trades", len(C), "last bar", AS["AAPL"]["t"][-1])
    print("-- excess 5d return of the top 4 vs the universe (mean %, t, by year)")
    for k in ("comp",) + ALPHAS: print(f"  {k:5}", excess(AS, S, k))
    print("-- sleeves (PF 21-23 / 24-25 | 2025 | by year)")
    P = SS.row("PRIMARY composite", ranked(C, "comp"))
    for k in ALPHAS: SS.row("alpha " + k[1:] + " alone", ranked(C, k))
    SS.row("composite, next-open entry", ranked(candidates(AS, ctx, S, nextopen=True), "comp"))
    rng = random.Random(182); null = []
    for _ in range(300):
        q = SS.take([dict(t, score=rng.random()) for t in C]); null.append((q["pf_pct"], q["ret_pct"]))
    pfs = sorted(a for a, _ in null); rets = sorted(b for _, b in null)
    print(f"placebo (300 random rankings): PF median {pfs[150]} 95th {pfs[285]} | ret median {rets[150]} 95th {rets[285]} | "
          f"share >= primary: PF {sum(a >= P['pf_pct'] for a in pfs) / 300:.3f} ret {sum(b >= P['ret_pct'] for b in rets) / 300:.3f}")
    print("-- as a filter of the live setup")
    T = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    v = lambda t: S.get(t["t"][:10], {}).get(t["sym"], {}).get("comp")
    vals = sorted(x for x in map(v, T) if x is not None); q1, q2 = vals[len(vals) // 3], vals[2 * len(vals) // 3]
    print("signals", len(T), "terciles", round(q1, 3), round(q2, 3), "without score", sum(v(t) is None for t in T))
    SS.row("champion (tilted)", T)
    SS.row("skip low composite third", [t for t in T if v(t) is None or v(t) > q1])
    SS.row("skip high composite third", [t for t in T if v(t) is None or v(t) <= q2])
    print("-- combined")
    sl = ranked(C, "comp")
    SS.row("shared slots: champion first + composite", [dict(t, score=t["score"] + 1000) for t in T] + sl)
    cm = SS.monthly(SS.take(T)["trades"]); am = SS.monthly(P["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = [cm.get(m, 0) for m in ms]; b = [am.get(m, 0) for m in ms]
    print("monthly corr", round(statistics.correlation(a, b), 2), "| sum champion", round(sum(a), 1), "sleeve", round(sum(b), 1),
          "| DD champion", SS.maxdd(a), "separate books", SS.maxdd([x + y for x, y in zip(a, b)]))

if __name__ == "__main__":
    main()
