"""Lab run 179 (2026-12-09): ICHIMOKU distance (own idea; web search this run returned only generic short-term-reversal pages, nothing new).
Features at signal bar i: kj = (c - Kijun26)/ATR-proxy, Kijun26 = (max high + min low over 26 bars)/2, scaled by c*vol (mean 14d true range / c);
sb = (c - SenkouB52)/c, SenkouB52 = (max high + min low over 52)/2 (cloud-edge proxy, unshifted).
Pre-registered: 4 skip rules (skip low/high tercile of each) picked on 2021-23 PF, confirmed on 2024-25. 2026 not used. Backtest only."""
import datetime
import lab, sweep, challenger
from lab_52wh import row

def ichi(h, l, c, i):
    if i is None or i < 53: return None
    kij = (max(h[i-25:i+1]) + min(l[i-25:i+1])) / 2
    sb = (max(h[i-51:i+1]) + min(l[i-51:i+1])) / 2
    tr = sum(max(h[k], c[k-1]) - min(l[k], c[k-1]) for k in range(i-13, i+1)) / 14
    if tr <= 0: return None
    return (c[i] - kij) / tr, (c[i] - sb) / c[i]

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    T0 = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    T = []
    for t in T0:
        A = AS[t["sym"]]; f = ichi(A["h"], A["l"], A["c"], IX[t["sym"]].get(t["t"][:10]))
        if f: T.append(dict(t, _kj=f[0], _sb=f[1]))
    print("trades with features:", len(T), "of", len(T0))
    row("CHAMPION (tilted)", T, kw, cut)
    Q = {}; RULES = []
    for k in ("_kj", "_sb"):
        v = sorted(t[k] for t in T); Q[k] = (v[len(v)//3], v[2*len(v)//3]); print(k, "terciles", Q[k])
        for nm, keep in (("low", lambda t, k=k: t[k] <= Q[k][0]), ("mid", lambda t, k=k: Q[k][0] < t[k] <= Q[k][1]), ("high", lambda t, k=k: t[k] > Q[k][1])):
            row(f"  bucket {k} {nm}", [t for t in T if keep(t)], kw, cut)
        RULES.append((f"skip low {k}", lambda t, k=k: t[k] > Q[k][0])); RULES.append((f"skip high {k}", lambda t, k=k: t[k] <= Q[k][1]))
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    row("early ref", [t for t in T if early(t)], kw, cut); row("late ref", [t for t in T if late(t)], kw, cut)
    E = {}
    for nm, keep in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and keep(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and keep(t)], kw, cut)
        row("full  " + nm, [t for t in T if keep(t)], kw, cut)
    print("EARLY PICK:", max(E, key=E.get), "variants tried: 4 skip rules (run179)")
