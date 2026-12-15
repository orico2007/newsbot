"""Lab run 230 (2026-12-15): VORTEX INDICATOR (Botes/Siepman 2010) direction as a conditioner of the champion's dips
(own idea; grep for vortex found nothing). VI+ = sum|H_t-L_(t-1)| / sum TR, VI- = sum|L_t-H_(t-1)| / sum TR over 14 bars.
Feature at signal bar i (signal day EXCLUDED): vd = VI+ - VI- ending at bar i-1. Hypothesis: a dip while downward
movement already dominates (vd very negative) is a trend break that does not revert; a dip with vd near zero/positive is a shock.
Pre-registered: 4 skip rules (skip vd lowest third / highest third / lowest half / highest half), pick on 2021-23, confirm 2024-25,
then early pick as 1.25x/0.75x tilt clipped with live tilt. Backtest only."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def vdiff(h, l, c, i, n=14):
    """VI+ minus VI- over the n bars ending at bar i-1, or None."""
    if i is None or i - n - 1 < 0: return None
    t0, t1 = i - n, i - 1
    vp = vm = tr = 0.0
    for t in range(t0, t1 + 1):
        vp += abs(h[t] - l[t - 1]); vm += abs(l[t] - h[t - 1])
        tr += max(h[t] - l[t], abs(h[t] - c[t - 1]), abs(l[t] - c[t - 1]))
    return None if tr <= 0 else (vp - vm) / tr

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        A = AS[t["sym"]]; v = vdiff(A["h"], A["l"], A["c"], IX[t["sym"]].get(t["t"][:10]))
        if v is None: continue
        F.append(f); T.append(dict(t, _v=v))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    a = sorted(t["_v"] for t in T); a1, a2 = a[len(a) // 3], a[2 * len(a) // 3]; med = a[len(a) // 2]
    print(f"vd terciles {a1:.3f}/{a2:.3f} median {med:.3f}")
    for nm, k in (("low third", lambda t: t["_v"] <= a1), ("mid", lambda t: a1 < t["_v"] <= a2), ("high third", lambda t: t["_v"] > a2)):
        row("  bucket " + nm, [t for t in T if k(t)], kw, cut)
    RULES = [("skip low third", lambda t: t["_v"] > a1), ("skip high third", lambda t: t["_v"] <= a2),
             ("skip low half", lambda t: t["_v"] > med), ("skip high half", lambda t: t["_v"] <= med)]
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    E = {}
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    for nm, k in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and k(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and k(t)], kw, cut)
        row("full  " + nm, [t for t in T if k(t)], kw, cut)
    pick = max(E, key=E.get); k = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, k)
    row("TILT 1.25/0.75 on early pick (clipped with live tilt)", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 4 skip rules + 1 tilt = 5 (run230)")
