"""Lab run 220: DIRECTION of the stock's last big news day as a conditioner of the champion's dips (own idea). Post-news
drift says prices keep moving the way the news pushed them, so a dip after good news might bounce better than a dip after
bad news. No news or earnings dates are cached: a "news day" is volume >= 1.8x the prior 20d average AND |daily move| >=
1.5x the prior 60d stdev (run 132's thresholds). Fixed before the first run: look at the most recent news day 6 to 63
sessions before the signal (the last 5 sessions belong to the dip itself).
    P1 (primary) skip dips whose last news day was DOWN (keep UP and none)
    V2 only UP        V3 only DOWN        V4 only none        V5 tilt 1.25x UP, 0.75x DOWN, 1x none
    V6 = P1 with a 126-session window
Cache 2021-25, 2026 sealed. Backtest only.
    python3 lab_newsdir.py"""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
import lab_filteraudit as FA
from lab_52wh import row
from lab_annprem import VOL_K, MOVE_K
from lab_dipthermo import clip_tilt

SKIP, BACK = 5, 63

def news_days(A):
    """{index: +1/-1} for every news day (no cooldown); uses only bars up to that day."""
    c, v, out = A["c"], A["v"], {}
    for i in range(61, len(c)):
        av = sum(v[i - 20:i]) / 20
        if not av or v[i] < VOL_K * av: continue
        sd = statistics.pstdev([c[j] / c[j - 1] - 1 for j in range(i - 60, i)])
        r = c[i] / c[i - 1] - 1
        if abs(r) >= MOVE_K * sd: out[i] = 1 if r > 0 else -1
    return out

def last_dir(ev, i, back=BACK, skip=SKIP):
    """direction of the latest news day in [i-back, i-skip-1], 0 if there is none."""
    for j in range(i - skip - 1, i - back - 1, -1):
        if j in ev: return ev[j]
    return 0

def pf(v):
    g = sum(x for x in v if x > 0); l = -sum(x for x in v if x < 0)
    return g / l if l else float("inf")

def main():
    AS, ctx = sweep.load_all(); kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
    sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
    live = sealed(challenger.live_like(AS, ctx)); flat = sealed(challenger.live_like(AS, ctx, tilt=False))
    live = [dict(t, _flat=f["pnl_pct"]) for t, f in zip(live, flat)]
    idx = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    EV = {s: news_days(A) for s, A in AS.items()}
    D = lambda t, ev=EV, back=BACK: last_dir(ev[t["sym"]], idx[t["sym"]][t["t"]], back)

    def show(name, X):
        row(name, X, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            v = [t for t in X if a <= t["t"][:4] <= b]
            if any(t["pnl_pct"] < 0 for t in v): row("   " + lbl, v, kw, cut)
            else: print(f"   {lbl}: n={len(v)}, no losing trade")

    show("CHAMPION (tilted)", live)
    V = {"P1 skip last-news-DOWN": [t for t in live if D(t) >= 0],
         "V2 only UP": [t for t in live if D(t) > 0],
         "V3 only DOWN": [t for t in live if D(t) < 0],
         "V4 only none": [t for t in live if D(t) == 0],
         "V5 tilt UP 1.25x / DOWN 0.75x": [dict(t, pnl_pct=t["pnl_pct"] if not D(t) else clip_tilt(t["pnl_pct"], t["_flat"], D(t) > 0)) for t in live],
         "V6 skip DOWN, 126 sessions": [t for t in live if D(t, back=126) >= 0]}
    for n, X in V.items(): show(n, X)

    print("\nflat per signal (before slot limits):")
    for per, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
        for k, nm in ((1, "UP"), (0, "none"), (-1, "DOWN")):
            v = [t["_flat"] for t in live if D(t) == k and a <= t["t"][:4] <= b]
            if v: print(f"  {per} {nm:4} n={len(v):3} win={100 * sum(x > 0 for x in v) / len(v):5.1f} avg={statistics.mean(v):+.2f} PF={pf(v):.2f}")
    P1 = V["P1 skip last-news-DOWN"]
    print("placebo P1, whole entry days (percentile beaten PF, ret):", FA.placebo(P1, live, True, seed=220))
    # null: move every stock's news days by a random circular shift, keep their directions and count
    gap = lambda ev: statistics.mean([t["_flat"] for t in live if D(t, ev) >= 0] or [0]) - statistics.mean([t["_flat"] for t in live if D(t, ev) < 0] or [0])
    rng, real, beat, N = random.Random(220), gap(EV), 0, 500
    for _ in range(N):
        sh = {}
        for s, ev in EV.items():
            n = len(AS[s]["c"]); k = rng.randrange(n)
            sh[s] = {(i + k) % n: d for i, d in ev.items()}
        beat += real > gap(sh)
    print(f"gap (UP+none minus DOWN) avg trade = {real:+.2f} pts; beats {100 * beat / N:.1f}% of shifted news dates")
    print("neighbours of P1:")
    for back in (21, 42, 84, 189):
        row(f"window {back}", [t for t in live if D(t, back=back) >= 0], kw, cut)
    for vk, mk in ((1.5, 1.5), (2.5, 1.5), (1.8, 1.0), (1.8, 2.5)):
        g = globals(); g["VOL_K"], g["MOVE_K"] = vk, mk
        ev = {s: news_days(A) for s, A in AS.items()}
        row(f"vol {vk} move {mk}", [t for t in live if D(t, ev) >= 0], kw, cut)
        g["VOL_K"], g["MOVE_K"] = VOL_K0, MOVE_K0

VOL_K0, MOVE_K0 = VOL_K, MOVE_K
if __name__ == "__main__":
    main()
