"""Lab run 161 (2026-12-07): downside beta (60d, SPY down days) and Corwin-Schultz high-low spread (20d) as SIZE TILTS (and a skip check) of the live setup. Own idea. Backtest only."""
import math, statistics, datetime
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

def dbeta(A, S_ret, dates, i, n=60):
    xs, ys = [], []
    for k in range(i-n+1, i+1):
        r = S_ret.get(A["t"][k][:10]); 
        if r is None or r >= 0: continue
        xs.append(r); ys.append(A["c"][k]/A["c"][k-1]-1)
    if len(xs) < 10: return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    v = sum((x-mx)**2 for x in xs)
    return sum((x-mx)*(y-my) for x, y in zip(xs, ys))/v if v else None

def cs(A, i, n=20):
    h, l = A["h"], A["l"]; vals = []
    for k in range(i-n+1, i+1):
        b = (math.log(max(h[k], h[k-1])/min(l[k], l[k-1])))**2
        g = (math.log(h[k]/l[k]))**2 + (math.log(h[k-1]/l[k-1]))**2
        # beta = sum of two single-day squared ranges; gamma = two-day range squared
        be = (math.log(h[k]/l[k]))**2 + (math.log(h[k-1]/l[k-1]))**2
        ga = (math.log(max(h[k], h[k-1])/min(l[k], l[k-1])))**2
        a = (math.sqrt(2*be)-math.sqrt(be))/(3-2*math.sqrt(2)) - math.sqrt(ga/(3-2*math.sqrt(2)))
        vals.append(max(0, 2*(math.exp(a)-1)/(1+math.exp(a))))
    return statistics.mean(vals)

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); S = lab.load_bars()["SPY"]
    cut = (datetime.date.fromisoformat(S[-1]["t"][:10]) - datetime.timedelta(days=365)).isoformat()
    sret = {S[k]["t"][:10]: S[k]["c"]/S[k-1]["c"]-1 for k in range(1, len(S))}
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    live = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        d = t["t"][:10]
        if B.get(d, (0, 0))[0] >= .10:
            i = IX[t["sym"]].get(d); A = AS[t["sym"]]; v = challenger.vol60(A, i) if i else None
            if v is not None and v >= 1.75 and i >= 65 and zreg(A, i, 20) < -1.5:
                db = dbeta(A, sret, None, i)
                if db is None or "h" not in A: continue
                live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0), _db=db, _cs=cs(A, i)))
    print("signals", len(live))
    row("LIVE ref", live, kw, cut)
    def mk(L, key, hi, lo=.75, top=1.25, third="hi"):
        s = sorted(t[key] for t in L); q = s[2*len(s)//3] if third == "hi" else s[len(s)//3]
        fl = (lambda t: t[key] > q) if third == "hi" else (lambda t: t[key] <= q)
        ms = [top if fl(t) else lo for t in L]; mean = statistics.mean(ms); out = []
        for t, m in zip(L, ms):
            u = dict(t); u["pnl_pct"] = t["pnl_pct"]*m/mean
            if "R" in u: u["R"] = t["R"]*m/mean
            out.append(u)
        return out
    for key in ("_db", "_cs"):
        for third in ("hi", "lo"):
            row(f"{key} tilt 1.25 if {third} third else .75", mk(live, key, 0, third=third), kw, cut)
        s = sorted(t[key] for t in live); q1, q2 = s[len(s)//3], s[2*len(s)//3]
        for nm, f in (("low", lambda t: t[key] <= q1), ("mid", lambda t: q1 < t[key] <= q2), ("high", lambda t: t[key] > q2)):
            row(f"  {key} {nm} third alone", [t for t in live if f(t)], kw, cut)
        for en, g in (("early", lambda t: t["t"][:4] <= "2023"), ("late", lambda t: t["t"][:4] >= "2024")):
            L = [t for t in live if g(t)]
            row(f"  {en} ref", L, kw, cut)
            for third in ("hi", "lo"):
                row(f"  {en} {key} tilt {third}", mk(L, key, 0, third=third), kw, cut)
    print("variants tried: 4 tilts + 6 thirds (+splits) (run161)")
