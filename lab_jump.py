"""Lab run 142 (2026-12-06): jump vs continuous variation (bipower variation relative jump RJ over 20d; largest single-day share of
20d squared returns; today's squared-return share) as conditioners of the live vol60+zreg setup. Web-seeded by search hits only
(unverified): https://pmc.ncbi.nlm.nih.gov/articles/PMC5542663 , https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109013000513 .
Backtest only; 2026 follows the same cut as lab_kurt (row() prints all data, discount 2026)."""
import datetime, math
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

def jump(A, i, n=20):
    c = A["c"]; r = [c[j]/c[j-1]-1 for j in range(i-n, i+1)]
    rv = sum(x*x for x in r[1:])
    if rv <= 0: return 0, 0, 0
    bv = math.pi/2*sum(abs(r[k])*abs(r[k-1]) for k in range(1, len(r)))
    rj = max(0.0, (rv-bv)/rv)
    mx = max(x*x for x in r[1:])/rv
    return rj, mx, r[-1]**2/rv

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(spy) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    live = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        if B.get(t["t"][:10], (0, 0))[0] >= .10:
            i = IX[t["sym"]].get(t["t"][:10]); v = challenger.vol60(AS[t["sym"]], i)
            if v is not None and v >= 1.75 and i is not None and i >= 65 and zreg(AS[t["sym"]], i, 20) < -1.5:
                a, b, c = jump(AS[t["sym"]], i)
                live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0), _rj=a, _mx=b, _td=c))
    row("LIVE (vol60+zreg)", live, kw, cut)
    nv = 0
    for key, nm in (("_rj", "RJ20"), ("_mx", "max-day share20"), ("_td", "today share")):
        s = sorted(t[key] for t in live); q1, q2 = s[len(s)//3], s[2*len(s)//3]
        row(nm + " low third", [t for t in live if t[key] <= q1], kw, cut)
        row(nm + " mid third", [t for t in live if q1 < t[key] <= q2], kw, cut)
        row(nm + " high third", [t for t in live if t[key] > q2], kw, cut)
        row(nm + " skip high third", [t for t in live if t[key] <= q2], kw, cut)
        row(nm + " skip low third", [t for t in live if t[key] > q1], kw, cut)
        nv += 5
        for en, f in (("early", lambda t: t["t"][:4] <= "2023"), ("late", lambda t: t["t"][:4] >= "2024")):
            row(f"  {en} ref", [t for t in live if f(t)], kw, cut)
            row(f"  {en} skip high", [t for t in live if f(t) and t[key] <= q2], kw, cut)
            row(f"  {en} skip low", [t for t in live if f(t) and t[key] > q1], kw, cut)
    print("variants tried:", nv, "+ splits")
