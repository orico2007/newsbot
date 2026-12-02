"""Lab run 118 (2026-12-02): Hou-Moskowitz 'price delay' (slow reaction to market news) as conditioner of the live vol60+zreg setup. Web idea (search-only seed: Hou & Moskowitz, RFS 2005 'Market frictions, price delay, and the cross-section of expected returns'). Backtest only."""
import datetime
import numpy as np
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

def r2(y, X):
    X = np.column_stack([np.ones(len(y)), X]); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ b; return 1 - res.var() / y.var() if y.var() > 0 else 0.0

def delay(A, i, sc, n=120):
    """D = 1 - R2(stock ~ SPY_t) / R2(stock ~ SPY_t, SPY_t-1..t-4); also |lag1 corr| share."""
    if i is None or i < n + 6: return None
    ds = A["t"][i - n - 4:i + 1]
    if any(d[:10] not in sc for d in ds): return None
    m = np.array([sc[d[:10]] for d in ds]); mr = m[1:] / m[:-1] - 1
    c = np.array(A["c"][i - n - 4:i + 1]); sr = c[1:] / c[:-1] - 1
    y = sr[4:]; X0 = mr[4:]
    XL = np.column_stack([mr[4 - k:len(mr) - k] for k in range(0, 5)])
    a, b = r2(y, X0), r2(y, XL)
    return 1 - a / b if b > 0 else None

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    sc = {b["t"][:10]: b["c"] for b in spy}
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    live = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        if B.get(t["t"][:10], (0, 0))[0] >= .10:
            i = IX[t["sym"]].get(t["t"][:10])
            if i is None or i < 130: continue
            v = challenger.vol60(AS[t["sym"]], i)
            if v is not None and v >= 1.75 and zreg(AS[t["sym"]], i, 20) < -1.5:
                d = delay(AS[t["sym"]], i, sc)
                if d is not None: live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0), _d=d))
    row("LIVE-like reference", live, kw, cut)
    s = sorted(t["_d"] for t in live); q1, q2 = s[len(s)//3], s[2*len(s)//3]
    print("cutoffs", round(q1, 3), round(q2, 3))
    row("highest delay third", [t for t in live if t["_d"] > q2], kw, cut)
    row("middle third", [t for t in live if q1 < t["_d"] <= q2], kw, cut)
    row("lowest delay third", [t for t in live if t["_d"] <= q1], kw, cut)
    row("skip lowest third", [t for t in live if t["_d"] > q1], kw, cut)
    print("variants tried: 4")
    for nm, f in (("early 2021-23", lambda t: t["t"][:4] <= "2023"), ("late 2024-26", lambda t: t["t"][:4] >= "2024")):
        row(nm + " ref", [t for t in live if f(t)], kw, cut)
        row(nm + " skip lowest", [t for t in live if f(t) and t["_d"] > q1], kw, cut)
        row(nm + " highest", [t for t in live if f(t) and t["_d"] > q2], kw, cut)
