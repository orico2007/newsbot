"""Lab run 152 (2026-12-06, daily round): does the SHAPE of a live signal matter? (own idea)
(1) confluence: how many of the live triggers A/E/F fire on the signal day; (2) persistence: did the same stock already fire
one of them in the previous 2 sessions ("repeat") or not ("fresh"). Rules fixed before the first run: filters k>=2, k==1,
fresh only, repeat only; size rules 1.25x/0.75x on top of the live tilt (clipped 0.5-1.5x), both directions shown; a direction
counts only if it is better on 2021-23 AND holds on 2024-25. Entries/exits 2021..2025; 2026 sealed. Backtest only."""
import random, statistics
from lab_trigabl import fires

END = "2025-12-31"
LOOKBACK = 2

def confluence(A, i, f=fires):
    """number of live rules (A, E, F) true on bar i."""
    return sum(bool(f(A, i, "live:" + x)) for x in "AEF")

def repeated(A, i, n=LOOKBACK, f=fires):
    """True if any live rule fired on one of the n bars before i (never looks at bar i or later)."""
    return any(bool(f(A, j, "live:AEF")) for j in range(max(0, i - n), i))

def resize(flat, mults, on, hi=1.25, lo=0.75):
    """flat trades re-sized by the live multiplier times hi (flag on) or lo (off), clipped 0.5-1.5."""
    out = []
    for t, m, f in zip(flat, mults, on):
        w = min(1.5, max(0.5, m * (hi if f else lo)))
        out.append(dict(t, pnl_pct=t["pnl_pct"] * w, R=t["R"] * w, w=w))
    return out

def variant(AS, ctx, kind):
    """weekly tracking rows for challenger.py: "fresh_only" (filter) or "fresh_tilt" (size rule) on the live setup."""
    import challenger
    live, flat = challenger.live_like(AS, ctx), challenger.live_like(AS, ctx, tilt=False)
    IX = {s: {d: i for i, d in enumerate(AS[s]["t"])} for s in {t["sym"] for t in flat}}
    fresh = [not repeated(AS[t["sym"]], IX[t["sym"]][t["t"]]) for t in flat]
    if kind == "fresh_only": return [t for t, f in zip(live, fresh) if f]
    mults = [(a["pnl_pct"] / b["pnl_pct"] if b["pnl_pct"] else 1.0) for a, b in zip(live, flat)]
    return resize(flat, mults, fresh)

def main():
    import sweep, challenger, research, lab
    import portfolio_test as PT
    import lab_filteraudit as FA
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; PORT = challenger.DEF_PORT
    live, flat = challenger.live_like(AS, ctx), challenger.live_like(AS, ctx, tilt=False)
    keep = [j for j, t in enumerate(flat) if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    live, flat = [live[j] for j in keep], [flat[j] for j in keep]
    mults = [(a["pnl_pct"] / b["pnl_pct"] if b["pnl_pct"] else 1.0) for a, b in zip(live, flat)]
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    at = [(AS[t["sym"]], IX[t["sym"]][t["t"]]) for t in flat]
    K = [confluence(A, i) for A, i in at]; REP = [repeated(A, i) for A, i in at]

    def line(name, T):
        P = lab.portfolio(T, **PORT); tt = P["trades"]
        def pf(a, b):
            q = FA.span(tt, a, b)
            return research.stat(q)["pf_pct"] if q else None
        w = statistics.fmean(t.get("w", 1.0) for t in tt)
        print(f"{name:40} n={P['n']:4} win={P['win']} PF={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']} sh={P['sharpe']} w={w:.2f} L12={pf('2025', '2025')} 21-23={pf('2021', '2023')} 24-25={pf('2024', '2025')} | "
              + " ".join(f"{y}:{pf(y, y)}" for y in ("2021", "2022", "2023", "2024", "2025")))
        return P

    pick = lambda T, on: [t for t, f in zip(T, on) if f]
    print("-- A. flat size splits")
    line("all champion signals", flat)
    groups = {"k=1": [k <= 1 for k in K], "k=2": [k == 2 for k in K], "k=3": [k == 3 for k in K], "k>=2": [k >= 2 for k in K],
              "fresh (no trigger in prior 2)": [not r for r in REP], "repeat": REP}
    for r in "AEF": groups[f"rule {r} true"] = [bool(fires(A, i, "live:" + r)) for A, i in at]
    for n, on in groups.items():
        print(f"  ({n}: signals {sum(on)})")
        if sum(on) >= 20: line("  " + n, pick(flat, on))
    print("-- B. filters on the champion (live tilt), with 1000 random thinnings of the same size (flat size)")
    line("CHAMPION (live tilt)", live)
    for n in ("k=1", "k>=2", "fresh (no trigger in prior 2)", "repeat"):
        on = groups[n]
        if sum(on) < 20: continue
        line("only " + n, pick(live, on))
        real = lab.portfolio(pick(flat, on), **PORT)
        res = [lab.portfolio(random.Random(s).sample(flat, sum(on)), **PORT) for s in range(1000)]
        print(f"      vs thinnings (flat): PF beats {sum(real['pf_pct'] > r['pf_pct'] for r in res) / 10:.1f}%, ret beats {sum(real['ret_pct'] > r['ret_pct'] for r in res) / 10:.1f}%")
    print("-- C. size rules on top of the live tilt (placebo: 1000 shuffles of the flag over signals)")
    for n, on in (("more size if k>=2", groups["k>=2"]), ("more size if k=1", groups["k=1"]),
                  ("more size if fresh", groups["fresh (no trigger in prior 2)"]), ("more size if repeat", REP)):
        P = line(n, resize(flat, mults, on))
        res = []
        for s in range(1000):
            sh = list(on); random.Random(s).shuffle(sh); res.append(lab.portfolio(resize(flat, mults, sh), **PORT))
        print(f"      placebo: PF beats {sum(P['pf_pct'] > r['pf_pct'] for r in res) / 10:.1f}%, ret beats {sum(P['ret_pct'] > r['ret_pct'] for r in res) / 10:.1f}%")
    print("-- D. neighbours of the lookback")
    for n in (1, 3, 5):
        rep = [repeated(A, i, n) for A, i in at]
        print(f"  (lookback {n}: repeat {sum(rep)})")
        line(f"more size if fresh, {n}", resize(flat, mults, [not r for r in rep]))
        line(f"more size if repeat, {n}", resize(flat, mults, rep))

if __name__ == "__main__":
    main()
