"""Lab run 232 (2026-12-16): COSKEWNESS with SPY as a conditioner of the champion's dips (own idea; grep for coskew
found nothing). Standardised coskewness (Harvey-Siddique 2000 style): E[e * m^2] / (sqrt(E[e^2]) * E[m^2]), where m is the
demeaned SPY daily return and e the residual of the stock's market-model fit, over the 126 returns ending the day BEFORE the
signal. Negative = the stock falls extra when the market moves a lot. Pre-registered: 4 skip rules (skip lowest third /
highest third / lowest half / highest half), pick on 2021-23, confirm 2024-25, then the early pick as a 1.25x/0.75x tilt
clipped with the live tilt. Backtest only."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def coskew(rs, rm):
    """Standardised coskewness of stock returns rs against market returns rm (same length), or None."""
    n = len(rs)
    if n < 3 or n != len(rm): return None
    ms, mm = sum(rs) / n, sum(rm) / n
    y = [r - ms for r in rs]; m = [r - mm for r in rm]
    smm = sum(x * x for x in m) / n
    if smm <= 0: return None
    beta = sum(a * b for a, b in zip(y, m)) / n / smm
    e = [a - beta * b for a, b in zip(y, m)]
    see = sum(x * x for x in e) / n
    if see <= 1e-18: return None
    return sum(a * b * b for a, b in zip(e, m)) / n / (see ** 0.5 * smm)

def feature(dates, c, spy_ret, i, n=126):
    """Coskewness over the n returns ending at bar i-1 (signal day excluded); None if history or SPY dates are missing."""
    if i is None or i - n - 1 < 0: return None
    rs, rm = [], []
    for t in range(i - n, i):
        m = spy_ret.get(dates[t][:10])
        if m is None: return None
        rs.append(c[t] / c[t - 1] - 1); rm.append(m)
    return coskew(rs, rm)

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    sret = {b["t"][:10]: b["c"] / a["c"] - 1 for a, b in zip(spy, spy[1:])}
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        A = AS[t["sym"]]; v = feature(A["t"], A["c"], sret, IX[t["sym"]].get(t["t"][:10]))
        if v is None: continue
        F.append(f); T.append(dict(t, _v=v))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    a = sorted(t["_v"] for t in T); a1, a2 = a[len(a) // 3], a[2 * len(a) // 3]; med = a[len(a) // 2]
    print(f"coskew terciles {a1:.3f}/{a2:.3f} median {med:.3f}")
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
    print("variants tried: 4 skip rules + 1 tilt = 5 (run232)")
