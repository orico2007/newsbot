"""Lab run 217, out-of-period check: a CLOSE-ONLY proxy of the frozen "buying weakness" rules on S&P 500 end-2015 members
1990-2015 (data: see lab_oos_sp500.py). Entry: RSI3 < 10 and top-half 63d mean |close change|; the order fills only if the
NEXT close is at least x below the signal close, at that close; x = the median gap between the signal close and 0.99 x signal
low on the price cache. Exit: first later close >= previous close x 1.0175, at that close. No stop.
    python3 lab_weakness3.py DATA"""
import random, statistics, sys
from collections import defaultdict
import lab, sweep, research
import lab_weakness as W
from sweep import rsi_wilder, SLIP

PERIODS = [("1990-94", "1990", "1994"), ("1995-99", "1995", "1999"), ("2000-02", "2000", "2002"),
           ("2003-07", "2003", "2007"), ("2008-09", "2008", "2009"), ("2010-15", "2010", "2015"), ("2021-25", "2021", "2025")]

def prep(dates, c):
    mv = [0.0] + [abs(c[i] / c[i - 1] - 1) for i in range(1, len(c))]
    vol = [None] * len(c); s = 0.0
    for i, x in enumerate(mv):
        s += x
        if i >= 63: s -= mv[i - 63]; vol[i] = s / 63
    return {"t": dates, "c": c, "r3": rsi_wilder(c, 3), "vol": vol}

def candidates(AS):
    """{date: [(sym, i)]} of all top-half names, and of those with RSI3 < 10 (most volatile first)."""
    elig = W.top_half({s: {A["t"][i]: A["vol"][i] for i in range(210, len(A["c"]) - 1) if A["vol"][i] is not None} for s, A in AS.items()})
    pool, sig = defaultdict(list), defaultdict(list)
    for s, A in AS.items():
        for i in range(210, len(A["c"]) - 1):
            d = A["t"][i]
            if (s, d) not in elig: continue
            pool[d].append((s, i))
            if A["r3"][i] is not None and A["r3"][i] < 10: sig[d].append((s, i))
    for v in sig.values(): v.sort(key=lambda x: -AS[x[0]]["vol"][x[1]])
    return pool, sig

def exit_close(c, j, target=0.0175):
    """first k > j with c[k] >= c[k-1]*(1+target); else the last bar, still open."""
    for k in range(j + 1, len(c)):
        if c[k] >= c[k - 1] * (1 + target): return k, True
    return len(c) - 1, False

def orders(AS, by, x, sectors, n_orders=4, max_pos=12, sector_cap=2, rnd=None):
    open_, taken = [], []
    for d in sorted(by):
        names = list(by[d])
        if rnd: rnd.shuffle(names)
        nxt = AS[names[0][0]]["t"][names[0][1] + 1]
        open_ = [p for p in open_ if p["t_exit"] >= nxt or not p["closed"]]
        free = min(n_orders, max_pos - len(open_))
        held = {p["sym"] for p in open_}; sec = defaultdict(int)
        for p in open_: sec[sectors.get(p["sym"])] += 1
        picks = []
        for s, i in names:
            if len(picks) >= free: break
            k = sectors.get(s)
            if s in held or (k and sector_cap and sec[k] >= sector_cap): continue
            picks.append((s, i)); sec[k] += 1
        for s, i in picks:
            c = AS[s]["c"]; j = i + 1
            if c[j] > c[i] * (1 - x): continue
            k, closed = exit_close(c, j)
            entry = c[j] * (1 + SLIP / 100); pnl = (c[k] * (1 - SLIP / 100) - entry) / entry * 100
            t = {"sym": s, "t": AS[s]["t"][j], "t_exit": AS[s]["t"][k], "pnl_pct": pnl, "R": pnl / 10, "held": k - j,
                 "closed": closed, "fill": c[j]}
            open_.append(t); taken.append(t)
    return taken

def pf(T): return research.stat(T)["pf_pct"] if T else None

def report(name, AS, pool, sig, x, sectors, draws=20):
    T = orders(AS, sig, x, sectors)
    P = []
    for k in range(draws):
        rnd = random.Random(k)
        fake = {d: rnd.sample(pool[d], min(len(v), len(pool[d]))) for d, v in sig.items()}
        P.append(orders(AS, fake, x, sectors, rnd=rnd))
    s = research.stat(T); mr, md = W.marked(AS, T)
    worst = min(t["pnl_pct"] for t in T); held = max(t["held"] for t in T)
    print(f"\n== {name}: n={s['n']} win={s['win']} PF={s['pf_pct']} avg={s['avg_pct']:+.2f}% mtm ret={mr} dd={md} worst={worst:.0f}% max held={held}")
    print(f"  {'period':8} | rule PF / avg% / n | random-pick PF / avg% (median of {draws}) | rule beats")
    for n, a, b in PERIODS:
        X = W.span(T, a, b)
        if len(X) < 20: continue
        Y = [W.span(p, a, b) for p in P]
        ap = [statistics.mean(t["pnl_pct"] for t in y) for y in Y]; av = statistics.mean(t["pnl_pct"] for t in X)
        print(f"  {n:8} | {pf(X):5} / {av:+.2f} / {len(X):5} | {statistics.median(pf(y) for y in Y):5} / {statistics.median(ap):+.2f} "
              f"| PF {sum(pf(X) > pf(y) for y in Y)}/{draws}, avg {sum(av > v for v in ap)}/{draws}")
    ys = sorted({t["t"][:4] for t in T})
    print("  PF by year:", {y: pf(W.span(T, y, y)) for y in ys})

def main(data):
    import lab_oos_sp500 as L
    full, _ = sweep.load_all()
    cache = {s: W.cut(A) for s, A in full.items()}
    # calibrate x on the cache: how far below the signal close the paper's limit sits
    gaps = [1 - A["l"][i] * 0.99 / A["c"][i] for A in cache.values() for r in [rsi_wilder(A["c"], 3)]
            for i in range(210, len(A["c"])) if r[i] is not None and r[i] < 10]
    x = statistics.median(gaps); print("x =", round(x, 4))
    import market
    CA = {s: prep(A["t"], A["c"]) for s, A in cache.items()}
    pool, sig = candidates(CA)
    report("fidelity: close-only proxy on the cache 2021-25", CA, pool, sig, x, market.SECTOR_OF)
    closes, sectors, _, _ = L.load(data)
    LONG = {s: prep(d, c) for s, (d, c) in closes.items() if len(c) > 400}
    LONG = {s: {k: v[sum(t < "1988-01-01" for t in A["t"]):] for k, v in A.items()} for s, A in LONG.items()}
    pool, sig = candidates(LONG)
    report("S&P 500 1990-2015, close-only", LONG, pool, sig, x, sectors)

if __name__ == "__main__":
    main(sys.argv[1])
