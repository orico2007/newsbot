"""Lab run 217, robustness of lab_weakness.py variant A (frozen paper rules; nothing here selects a new rule).
(1) orders only for the best K signals (a live bot must choose before it knows what fills); (2) placebo: the same limit
mechanics on random days/stocks; (3) costs and trade-through; (4) neighbouring parameters; (5) symbol halves, drop top names,
a disaster stop; (6) close-only proxy on S&P 500 1990-2015 (python3 lab_weakness2.py DATA).
    python3 lab_weakness2.py [DATA]"""
import random, statistics, sys
from collections import defaultdict
import lab, sweep, challenger, research, market
import lab_weakness as W
from sweep import SLIP

def data():
    full, ctx = sweep.load_all()
    AS = {s: W.cut(A) for s, A in full.items()}
    atrp = {s: W.atrp63(A) for s, A in AS.items()}
    r3 = {s: sweep.rsi_wilder(A["c"], 3) for s, A in AS.items()}
    elig = W.top_half({s: {A["t"][i]: atrp[s][i] for i in range(len(A["c"])) if atrp[s][i] is not None} for s, A in AS.items()})
    return full, ctx, AS, atrp, r3, elig

def signals(AS, atrp, r3, elig, level=10):
    """{signal date: [(sym, i)] best ATR% first}."""
    by = defaultdict(list)
    for s, A in AS.items():
        for i in range(210, len(A["c"]) - 1):
            if r3[s][i] is not None and r3[s][i] < level and (s, A["t"][i]) in elig: by[A["t"][i]].append((s, i))
    for v in by.values(): v.sort(key=lambda x: -atrp[x[0]][x[1]])
    return by

def live_orders(AS, by, off=0.01, target=0.0175, orders=4, stop_k=None, slip=SLIP, through=0.0, max_pos=12, sector_cap=2, rnd=None):
    """Day by day: after the close, rest buy limits only for `orders` names (never more than the free slots, sector cap
    counted over open positions plus resting orders). What fills is taken; there is no replacing an unfilled order."""
    open_, taken, placed = [], [], 0
    for d in sorted(by):
        names = list(by[d])
        if rnd: rnd.shuffle(names)
        # positions still open at the NEXT session's open (when the orders work)
        nxt = AS[names[0][0]]["t"][names[0][1] + 1]
        open_ = [p for p in open_ if p["t_exit"] >= nxt or not p["closed"]]
        free = min(orders, max_pos - len(open_))
        held = {p["sym"] for p in open_}; sec = defaultdict(int)
        for p in open_: sec[market.SECTOR_OF.get(p["sym"])] += 1
        picks = []
        for s, i in names:
            if len(picks) >= free: break
            k = market.SECTOR_OF.get(s)
            if s in held or (k and sector_cap and sec[k] >= sector_cap): continue
            picks.append((s, i)); sec[k] += 1
        for s, i in picks:
            placed += 1; A = AS[s]; j = i + 1
            fill = W.limit_fill(A, j, A["l"][i] * (1 - off), through)
            if fill is None: continue
            stop = fill - stop_k * A["atr"][i] if stop_k else None
            px, jx, closed = W.exit_target(A, j, fill, target, stop, None, through, stop_from=j if stop else None)
            entry = fill * (1 + slip / 100); pnl = (px * (1 - slip / 100) - entry) / entry * 100
            t = {"sym": s, "t": A["t"][j], "t_exit": A["t"][jx], "pnl_pct": pnl, "R": pnl / 10, "held": jx - j, "closed": closed,
                 "fill": fill}
            open_.append(t); taken.append(t)
    return taken, placed

def stats(AS, T, size=0.10):
    s = research.stat(T); eq = 1.0
    for t in sorted(T, key=lambda t: t["t_exit"]): eq *= 1 + size * t["pnl_pct"] / 100
    mr, md = W.marked(AS, [dict(t, size=size) for t in T])
    ys = {y: research.stat(W.span(T, y, y))["pf_pct"] for y in sorted({t["t"][:4] for t in T})}
    return {"n": s["n"], "win": s["win"], "pf": s["pf_pct"], "avg": s["avg_pct"], "ret": mr, "dd": md, "years": ys}

def line(name, r):
    print(f"{name:52} n={r['n']:4} win={r['win']:5} PF={r['pf']:5} avg={r['avg']:+.2f}% mtm ret={r['ret']:6} dd={r['dd']:5} | {r.get('years', '')}", flush=True)

def combined(AS, champ, T, size):
    """champion keeps its own trades at 10%; the sleeve runs beside it with its own slots at `size` per trade."""
    return W.marked(AS, champ + [dict(t, size=size) for t in T])

def main():
    full, ctx, AS, atrp, r3, elig = data()
    by = signals(AS, atrp, r3, elig)
    champ = lab.portfolio([t for t in challenger.live_like(full, ctx) if t["t"] <= W.END], **W.KW)["trades"]
    print("champion mtm ret/dd", W.marked(AS, champ))

    print("\n== (1) orders placed before fills are known")
    base = None
    for n in (4, 6, 8, 12):
        T, placed = live_orders(AS, by, orders=n)
        line(f"{n} resting orders a day ({len(T)}/{placed} filled)", stats(AS, T))
        if n == 4: base = T
    R = [stats(AS, live_orders(AS, by, rnd=random.Random(k))[0]) for k in range(20)]
    for key in ("pf", "ret", "dd"):
        v = sorted(r[key] for r in R); print(f"  random order among signals, 20 draws: {key} median {statistics.median(v)} range {v[0]}..{v[-1]}")
    print("  champion + sleeve own slots: 2.5%:", combined(AS, champ, base, .025), " 5%:", combined(AS, champ, base, .05),
          " 10%:", combined(AS, champ, base, .10))
    last = [t for t in base if t["t"][:4] == "2025"]; line("  4 orders, last 12 months (2025)", dict(stats(AS, last), years=""))

    print("\n== (2) placebo: same limit mechanics, same number of signals per day, random top-half names (no RSI3 rule)")
    pool = defaultdict(list)
    for s, A in AS.items():
        for i in range(210, len(A["c"]) - 1):
            if (s, A["t"][i]) in elig: pool[A["t"][i]].append((s, i))
    P, F = [], []
    for k in range(40):
        rnd = random.Random(k)
        fake = {d: rnd.sample(pool[d], min(len(v), len(pool[d]))) for d, v in by.items()}
        T, placed = live_orders(AS, fake, rnd=rnd); P.append(stats(AS, T)); F.append(len(T) / placed)
    real = stats(AS, base)
    for key in ("pf", "avg", "ret", "win"):
        v = sorted(r[key] for r in P)
        print(f"  {key:4} real {real[key]:7}  placebo median {statistics.median(v):7.2f} range {v[0]}..{v[-1]}  real beats {sum(real[key] > x for x in v)}/40")
    print("  placebo fill rate %.2f" % statistics.mean(F))

    print("\n== (3) costs and fills (4 orders)")
    for name, a in (("slip 0.10% per side", dict(slip=0.10)), ("slip 0.20% per side", dict(slip=0.20)),
                    ("trade-through 0.1% needed", dict(through=0.001)), ("trade-through 0.5% needed", dict(through=0.005))):
        line(name, stats(AS, live_orders(AS, by, **a)[0]))

    print("\n== (4) neighbours (sensitivity only)")
    for name, a, lv in (("RSI3<5", {}, 5), ("RSI3<15", {}, 15), ("RSI3<20", {}, 20), ("limit = signal low", dict(off=0.0), 10),
                        ("limit 0.5% under low", dict(off=0.005), 10), ("limit 2% under low", dict(off=0.02), 10),
                        ("target 1%", dict(target=0.01), 10), ("target 3%", dict(target=0.03), 10),
                        ("disaster stop 6 ATR", dict(stop_k=6.0), 10), ("stop 4 ATR, no time exit", dict(stop_k=4.0), 10)):
        line(name, stats(AS, live_orders(AS, by if lv == 10 else signals(AS, atrp, r3, elig, lv), **a)[0]))

    print("\n== (5) concentration")
    syms = sorted(AS)
    pfs = []
    for k in range(40):
        rnd = random.Random(k); keep = set(rnd.sample(syms, len(syms) // 2))
        sub = {d: w for d, v in by.items() if (w := [x for x in v if x[0] in keep])}
        pfs.append(stats(AS, live_orders(AS, sub)[0])["pf"])
    pfs.sort(); print(f"  random symbol halves (40): PF min {pfs[0]} median {statistics.median(pfs)} max {pfs[-1]}")
    gain = defaultdict(float)
    for t in base: gain[t["sym"]] += t["pnl_pct"]
    top = sorted(gain, key=gain.get, reverse=True)[:10]
    sub = {d: w for d, v in by.items() if (w := [x for x in v if x[0] not in top])}
    line("without the 10 best names " + ",".join(top[:5]) + "..", stats(AS, live_orders(AS, sub)[0]))

if __name__ == "__main__":
    main()
