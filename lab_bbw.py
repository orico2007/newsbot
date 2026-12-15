"""Lab run 228 (2026-12-15): BOLLINGER BANDWIDTH REGIME of the stock before the signal, as skip filter / size tilt of the live
champion (own idea; log has no 'bandwidth'/'squeeze' entry: vol level/ratio/vol-of-vol were tested, not the band-width percentile
traders call a squeeze). Hypothesis: a dip out of a compressed band (low bw percentile) is a sudden shock that mean-reverts; a dip
inside already-wide bands is a trend/regime break that does not.
Feature at signal bar i (signal day EXCLUDED): bw_t = std20/mean20 of closes ending at bar t; bwp = share of the 120 values
bw_(i-120..i-1) that are <= bw_(i-1). Pre-registered: 4 rules (skip low / high third of bwp, skip low / high half), picked on
2021-23 PF, confirmed on 2024-25; early pick then tried as 1.25x/0.75x tilt clipped with the live tilt. Backtest only."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def bw(c, t, n=20):
    w = c[t - n + 1:t + 1]
    m = sum(w) / n
    return None if m <= 0 else (sum((a - m) ** 2 for a in w) / (n - 1)) ** .5 / m

def bwp(c, i, look=120):
    """percentile of the latest bandwidth (bar i-1) within the previous `look` values, or None."""
    if i is None or i - look - 20 < 0: return None
    cur = bw(c, i - 1)
    hist = [bw(c, t) for t in range(i - look, i)]
    if cur is None or any(h is None for h in hist): return None
    return sum(h <= cur for h in hist) / look

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        A = AS[t["sym"]]; v = bwp(A["c"], IX[t["sym"]].get(t["t"][:10]))
        if v is None: continue
        F.append(f); T.append(dict(t, _v=v))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    a = sorted(t["_v"] for t in T); a1, a2 = a[len(a) // 3], a[2 * len(a) // 3]; med = a[len(a) // 2]
    print(f"bwp terciles {a1:.3f}/{a2:.3f} median {med:.3f}")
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
    print("variants tried: 4 skip rules + 1 tilt = 5 (run228)")
