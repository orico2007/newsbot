"""Lab run 119 (2026-12-02): market style leadership (QQQ/SPY and IWM/SPY 20d relative return) as conditioner of the live vol60+zreg setup. Own idea. Backtest only."""
import datetime
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

def rel(bars, sym, n=20):
    s = {b["t"][:10]: b["c"] for b in bars[sym]}; p = {b["t"][:10]: b["c"] for b in bars["SPY"]}
    ds = sorted(set(s) & set(p)); out = {}
    for k in range(n, len(ds)):
        out[ds[k]] = (s[ds[k]] / s[ds[k-n]] - p[ds[k]] / p[ds[k-n]]) * 100 if False else (s[ds[k]]/s[ds[k-n]] - p[ds[k]]/p[ds[k-n]]) * 100
    return out

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); bars = lab.load_bars(); spy = bars["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(spy) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    Q, R = rel(bars, "QQQ"), rel(bars, "IWM")
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    live = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        d = t["t"][:10]
        if B.get(d, (0, 0))[0] >= .10:
            i = IX[t["sym"]].get(d); v = challenger.vol60(AS[t["sym"]], i)
            if v is not None and v >= 1.75 and i is not None and i >= 25 and zreg(AS[t["sym"]], i, 20) < -1.5 and d in Q and d in R:
                live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0), _q=Q[d], _r=R[d]))
    row("LIVE (vol60+zreg)", live, kw, cut)
    for k, nm in (("_q", "QQQ-SPY 20d"), ("_r", "IWM-SPY 20d")):
        s = sorted(t[k] for t in live); q1, q2 = s[len(s)//3], s[2*len(s)//3]
        print(nm, "cutoffs", round(q1, 2), round(q2, 2))
        row(nm + " low third", [t for t in live if t[k] <= q1], kw, cut)
        row(nm + " mid third", [t for t in live if q1 < t[k] <= q2], kw, cut)
        row(nm + " high third", [t for t in live if t[k] > q2], kw, cut)
        row(nm + " skip low third", [t for t in live if t[k] > q1], kw, cut)
        row(nm + " skip high third", [t for t in live if t[k] <= q2], kw, cut)
        for n_, f in (("early 2021-23", lambda t: t["t"][:4] <= "2023"), ("late 2024-26", lambda t: t["t"][:4] >= "2024")):
            row("  " + n_ + " ref", [t for t in live if f(t)], kw, cut)
            row("  " + n_ + " skip low", [t for t in live if f(t) and t[k] > q1], kw, cut)
            row("  " + n_ + " skip high", [t for t in live if f(t) and t[k] <= q2], kw, cut)
    print("variants tried: 4 splits x2 series")
