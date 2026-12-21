"""Lab run 275 (2026-12-21): SIGNAL DROUGHT and REPEAT-DIP history as conditioners of the champion's dips (own idea; grep for drought / second dip / prior dip found nothing).
Measures use only EARLIER champion signals (strictly before the signal date). Flag = above the EXPANDING median of earlier signals; 8 skip rules, pick on 2021-23, confirm 2024-25, 1.25x/0.75x tilt. 2026 sealed.
Usage: python3 lab_drought.py"""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

NAMES = ("drought", "rep90", "since_same", "recent5")

def sig_measures(all_sigs):
    """all_sigs: list of dicts with t (YYYY-MM-DD...), sym. Returns {id(sig): measures}, using only signals dated strictly earlier."""
    D = lambda t: datetime.date.fromisoformat(t[:10])
    srt = sorted(all_sigs, key=lambda x: x["t"]); out = {}; days = sorted({D(x["t"]) for x in srt})
    for x in srt:
        d = D(x["t"]); earlier = [D(y["t"]) for y in srt if y["t"][:10] < x["t"][:10]]
        if not earlier: out[id(x)] = None; continue
        last = max(earlier)
        same = [D(y["t"]) for y in srt if y["t"][:10] < x["t"][:10] and y["sym"] == x["sym"]]
        out[id(x)] = {"drought": (d - last).days,
                      "rep90": sum(1 for e in same if (d - e).days <= 90),
                      "since_same": (d - max(same)).days if same else 999,
                      "recent5": sum(1 for e in earlier if (d - e).days <= 7)}
    return out

def pf(x):
    g = sum(v for v in x if v > 0); b = -sum(v for v in x if v < 0)
    return g / b if b else 99.0

def expanding_flags(vals, warm=20):
    """vals in time order (None allowed). flag True where value > median of all EARLIER values."""
    out, seen = [], []
    for v in vals:
        out.append(bool(v is not None and len(seen) >= warm and v > statistics.median(seen)))
        if v is not None: seen.append(v)
    return out

def main():
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    SM = sig_measures(tl)
    F, T = [], []
    for f, t in zip(flat, tl):
        if not "2021" <= t["t"][:4] <= "2025": continue
        F.append(f); T.append(dict(t, _flat=f["pnl_pct"], _m=SM.get(id(t))))
    order = sorted(range(len(T)), key=lambda k: T[k]["t"])
    for nm in NAMES:
        fl = expanding_flags([T[k]["_m"][nm] if T[k]["_m"] else None for k in order])
        for k, v in zip(order, fl): T[k]["_" + nm] = v
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T), "| with measures:", sum(bool(t["_m"]) for t in T))
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = []
    for nm in NAMES:
        RULES += [(f"{nm} high", (lambda n: lambda t: t["_" + n])(nm)), (f"{nm} low", (lambda n: lambda t: not t["_" + n])(nm))]
    E = {}
    for nm, k in RULES:
        U = [t for t in T if k(t)]
        if len(U) < 10: print(f"  {nm}: only {len(U)} signals, skipped"); E[nm] = 0; continue
        x = [t["_flat"] for t in U]
        print(f"  {nm}: per signal flat n={len(x)} avg={statistics.mean(x):+.2f}% PF={pf(x):.2f}")
        P = row("early " + nm, [t for t in U if early(t)], kw, cut); E[nm] = P["pf_pct"] if P["n"] >= 30 else 0
        row("late  " + nm, [t for t in U if late(t)], kw, cut)
        row("full  " + nm, U, kw, cut)
    pick = max(E, key=E.get); k = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, k)
    row("TILT 1.25/0.75 on early pick", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    rng = random.Random(275); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 8 skip rules + 1 tilt = 9 (run 275)")

if __name__ == "__main__":
    main()
