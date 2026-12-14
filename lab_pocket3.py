"""Lab run 219: is the 40d pocket-pivot flag on champion dips luck? Null models on per-signal average trade (flat size),
2021-25 only: (1) each symbol's pivot days moved by a random circular shift, (2) random price-pattern days (no volume test)
flagged at the pivot rate. `open2026` prints the frozen flag on 2026 (opened once, after the nulls). python3 lab_pocket3.py"""
import random, statistics, sys
import sweep, challenger, research
import lab_pocket as P

BACK = 40

def gap(flat, flags):
    a = [t["pnl_pct"] for t, x in zip(flat, flags) if x]; b = [t["pnl_pct"] for t, x in zip(flat, flags) if not x]
    return statistics.mean(a) - statistics.mean(b) if a and b else None

def flags_from(flat, idx, days, back=BACK):
    """days: {sym: set of bar indices}; True if a day lies in the `back` sessions before the signal."""
    return [any(j in days.get(t["sym"], ()) for j in range(max(0, idx[t["sym"]][t["t"]] - back), idx[t["sym"]][t["t"]])) for t in flat]

def shifted(days, lengths, rng, start=210):
    out = {}
    for s, D in days.items():
        span = lengths[s] - start; k = rng.randrange(span)
        out[s] = {start + (j - start + k) % span for j in D}
    return out

def main(open2026=False):
    AS, ctx = sweep.load_all()
    every = challenger.live_like(AS, ctx, tilt=False)
    flat = [t for t in every if t["t"][:4] <= "2025"]
    idx = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    piv = {s: {i for i in range(210, len(A["c"])) if P.pivot(A, i) is not None} for s, A in AS.items()}
    price = {s: [i for i in range(210, len(A["c"])) if P.pivot(A, i, volume=False) is not None] for s, A in AS.items()}
    rate = sum(map(len, piv.values())) / sum(map(len, price.values()))
    f = flags_from(flat, idx, piv); real = gap(flat, f)
    lengths = {s: len(A["c"]) for s, A in AS.items()}
    print(f"real gap {real:+.2f} points per trade, flagged {sum(f)}/{len(f)}; pivot share of price-pattern days {rate:.2f}")
    for name, draw in (("circular shift", lambda r: shifted(piv, lengths, r)),
                       ("random price-pattern days", lambda r: {s: {i for i in v if r.random() < rate} for s, v in price.items()})):
        rng = random.Random(219); G = []; share = []
        for _ in range(500):
            x = flags_from(flat, idx, draw(rng)); g = gap(flat, x); share.append(sum(x) / len(x))
            if g is not None: G.append(g)
        G.sort()
        print(f"  null {name:26} median {statistics.median(G):+.2f}  95th {G[int(.95 * len(G))]:+.2f}  real beats {sum(real > g for g in G) / len(G):.1%}  flagged share {statistics.mean(share):.2f}")
    if open2026:
        now = [t for t in every if t["t"][:4] == "2026"]; g = flags_from(now, idx, piv)
        for x in (True, False):
            s = research.stat([t for t, y in zip(now, g) if y == x])
            print(f"  2026 pivot={x}: n={s['n']} win={s['win']} avg={s['avg_pct']} PF={s['pf_pct']}")

if __name__ == "__main__":
    main("open2026" in sys.argv)
