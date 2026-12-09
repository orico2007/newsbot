"""Lab run 181 (2026-12-09): DIP-BUYING THERMOMETER (own idea). Is buying pullbacks currently paying across the whole universe?
Dense version of run 44's self-timing: not the live setup's own few trades, but EVERY raw A/E/F trigger day in the universe
(trend s50_200 only, no market/breadth/vol/z filters), simulated with the live exit (prior high, hold 7, stop 4 ATR).
thermo(d, W) = mean pnl of raw trades that CLOSED in the W sessions strictly before d (needs >= MIN_N trades).
Rules fixed before the first run: W = 20 and 60 sessions; skip live signals when thermo is in the low or high tercile
(4 rules) plus skip when thermo < 0 (2 rules). Pick on 2021-23 PF, confirm 2024-25, 2026 not used. Backtest only."""
import bisect, datetime
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row

MIN_N = 10

def clip_tilt(tilted, flat, on, hi=1.25, lo=0.75):
    """live tilt multiplier times one extra flag, clipped to 0.5-1.5x. on=None (no history) leaves the live size."""
    if on is None or not flat: return tilted
    return flat * min(1.5, max(0.5, tilted / flat * (hi if on else lo)))

def diagnostics(T, closed, cal, kw, draws=500, seed=181):
    """not candidates: neighbouring windows, and a circular-shift placebo (same autocorrelated series, wrong dates)."""
    import random
    def run(vals):
        v = sorted(x for x, t in zip(vals, T) if x is not None and t["t"][:4] <= "2025"); q = v[len(v) // 3]
        P = lab.portfolio([t for x, t in zip(vals, T) if x is None or x > q], **kw)
        return P["pf_pct"], P["ret_pct"], P["mdd"]
    for W in (10, 15, 20, 30, 40):
        print("window", W, "skip low third -> PF, ret, dd", run([thermo(closed, cal, t["t"][:10], W) for t in T]))
    days = [d for d in cal if "2021-01-01" <= d]; series = [thermo(closed, cal, d, 20) for d in days]
    at = {d: k for k, d in enumerate(days)}; real = run([t["_w20"] for t in T]); rng = random.Random(seed); null = []
    for _ in range(draws):
        off = rng.randrange(60, len(days) - 60)
        null.append(run([series[(at[t["t"][:10]] + off) % len(days)] for t in T]))
    print("placebo draws", draws, "share of shifted series with PF >= real:", sum(n[0] >= real[0] for n in null) / draws,
          "| median null PF", sorted(n[0] for n in null)[draws // 2], "| share with ret >= real:", sum(n[1] >= real[1] for n in null) / draws)

def thermo(closed, cal, d, W, min_n=MIN_N):
    """closed: list of (exit_date, pnl) sorted by exit date; cal: sorted session dates. Uses exits in [d-W sessions, d)."""
    j = bisect.bisect_left(cal, d)
    if j < W: return None
    lo = bisect.bisect_left(closed, (cal[j - W],)); hi = bisect.bisect_left(closed, (d,))
    if hi - lo < min_n: return None
    return sum(p for _, p in closed[lo:hi]) / (hi - lo)

if __name__ == "__main__":
    import lab_filteraudit as FA
    AS, ctx = sweep.load_all(); bars = lab.load_bars(); spy = bars["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    cal = [x["t"][:10] for x in spy]
    closed = []
    for sym, A in AS.items():
        for i in range(205, len(A["c"]) - 2):
            if not (FA.fires(A, i, "live:AEF") and FA.trend_ok(A, i, "long", "s50_200")): continue
            r = FA.sim(A, i, "long", 4.0, "prevhl", 7)
            # trades cut off by the end of the data have not really closed
            if r and not (r["te"] == A["t"][-1] and r["held"] < 7): closed.append((r["te"][:10], r["pnl_pct"]))
    closed.sort()
    print("raw closed trades", len(closed), "data to", last)
    T0 = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    T = [dict(t, _flat=f["pnl_pct"], _w20=thermo(closed, cal, t["t"][:10], 20), _w60=thermo(closed, cal, t["t"][:10], 60))
         for t, f in zip(T0, flat)]
    print("signals:", len(T), "without a reading (kept, neutral): w20", sum(t["_w20"] is None for t in T), "w60", sum(t["_w60"] is None for t in T))
    base = row("CHAMPION (tilted)", T, kw, cut)
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    row("early ref", [t for t in T if early(t)], kw, cut); row("late ref", [t for t in T if late(t)], kw, cut)
    RULES = []
    for k in ("_w20", "_w60"):
        v = sorted(t[k] for t in T if t["t"][:4] <= "2025" and t[k] is not None); q1, q2 = v[len(v) // 3], v[2 * len(v) // 3]
        print(k, "terciles (2021-25)", round(q1, 3), round(q2, 3), "share<0", round(sum(x < 0 for x in v) / len(v), 3))
        for nm, keep in (("low", lambda t, k=k, q1=q1: t[k] is not None and t[k] <= q1), ("mid", lambda t, k=k, q1=q1, q2=q2: t[k] is not None and q1 < t[k] <= q2), ("high", lambda t, k=k, q2=q2: t[k] is not None and t[k] > q2)):
            row(f"  bucket {k} {nm}", [t for t in T if keep(t)], kw, cut)
        RULES += [(f"skip low {k}", lambda t, k=k, q1=q1: t[k] is None or t[k] > q1), (f"skip high {k}", lambda t, k=k, q2=q2: t[k] is None or t[k] <= q2),
                  (f"skip {k}<0", lambda t, k=k: t[k] is None or t[k] >= 0)]
    E = {}
    for nm, keep in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and keep(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and keep(t)], kw, cut)
        row("full  " + nm, [t for t in T if keep(t)], kw, cut)
    pick = max(E, key=E.get); keep = dict(RULES)[pick]
    print("EARLY PICK:", pick)
    key = pick.split()[1].split("<")[0] if "<0" in pick else pick.split()[-1]
    on = lambda t: None if t[key] is None else keep(t)
    row("TILT on early pick 1.25/0.75, clipped", [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], on(t))) for t in T], kw, cut)
    for y in ("2021", "2022", "2023", "2024", "2025", "2026"):
        g = [t for t in T if t["t"][:4] == y]
        print(y, "signals", len(g), "removed by pick", sum(not keep(t) for t in g), "mean pnl removed",
              round(sum(t["_flat"] for t in g if not keep(t)) / max(1, sum(not keep(t) for t in g)), 2))
    diagnostics(T, closed, cal, kw)
