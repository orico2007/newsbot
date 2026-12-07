"""Lab run 160 (2026-12-07, web idea): 'drift regime' gate (arXiv 2511.12490): UpFraction63 = share of up days in prior 63 sessions (day t excluded), and 10d reversal, as conditioners of the live vol60+zreg setup. Backtest only."""
import datetime
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

def upfrac(A, i, n=63):
    c = A["c"]
    return sum(1 for k in range(i-n, i) if c[k]/c[k-1] > 1) / n

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(spy) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    live = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        if B.get(t["t"][:10], (0, 0))[0] >= .10:
            i = IX[t["sym"]].get(t["t"][:10])
            if i is None or i < 70: continue
            v = challenger.vol60(AS[t["sym"]], i)
            if v is not None and v >= 1.75 and zreg(AS[t["sym"]], i, 20) < -1.5:
                live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0), _u=upfrac(AS[t["sym"]], i)))
    row("LIVE (vol60+zreg)", live, kw, cut)
    s = sorted(t["_u"] for t in live); q1, q2 = s[len(s)//3], s[2*len(s)//3]; print("UpFrac terciles", round(q1,3), round(q2,3))
    V = [("up63>0.60 (paper regime)", lambda t: t["_u"] > .60), ("up63<=0.60", lambda t: t["_u"] <= .60),
         ("up63>0.55", lambda t: t["_u"] > .55), ("up63<=0.55", lambda t: t["_u"] <= .55),
         ("low third", lambda t: t["_u"] <= q1), ("mid third", lambda t: q1 < t["_u"] <= q2), ("high third", lambda t: t["_u"] > q2),
         ("skip low third", lambda t: t["_u"] > q1)]
    for nm, f in V:
        row(nm, [t for t in live if f(t)], kw, cut)
        for en, g in (("early", lambda t: t["t"][:4] <= "2023"), ("late", lambda t: t["t"][:4] >= "2024")):
            row("   " + en, [t for t in live if f(t) and g(t)], kw, cut)
    print("variants tried:", len(V))
