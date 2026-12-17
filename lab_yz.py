"""Lab run 247 (2026-12-17): RANGE-BASED VOLATILITY (Yang-Zhang / Garman-Klass) as a conditioner of the champion's dips
(own idea; grep of the log for yang-zhang / garman found nothing; run 49/228 used close-only or Bollinger width).
Measures at the signal bar i (bars up to i only):
 gapshare: share of 20d close-to-close variance that came overnight (sum ln(o/c_prev)^2 / sum ln(c/c_prev)^2)
 yzratio : Yang-Zhang vol20 / close-to-close vol20 (how much the day's range adds beyond closes)
 gkrel   : Garman-Klass vol10 / Garman-Klass vol60 (is range volatility expanding)
Flag = measure above the EXPANDING median of earlier champion signals (no look-ahead; first 20 signals unflagged).
6 skip rules (with / without flag per measure), pick on 2021-23 PF, confirm 2024-25, then a 1.25x/0.75x tilt. 2026 sealed.
Usage: python3 lab_yz.py"""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

def lnr(a, b): return math.log(a / b) if a > 0 and b > 0 else 0.0

def measures(A, i):
    o, h, l, c = A["o"], A["h"], A["l"], A["c"]
    if i < 61: return None
    gap2 = sum(lnr(o[k], c[k - 1]) ** 2 for k in range(i - 19, i + 1))
    cc2 = sum(lnr(c[k], c[k - 1]) ** 2 for k in range(i - 19, i + 1))
    if cc2 <= 0: return None
    # Yang-Zhang (zero-mean simplification) 20d
    n = 20; kk = 0.34 / (1.34 + (n + 1) / (n - 1))
    so = sum(lnr(o[k], c[k - 1]) ** 2 for k in range(i - 19, i + 1)) / n
    sc = sum(lnr(c[k], o[k]) ** 2 for k in range(i - 19, i + 1)) / n
    rs = sum(lnr(h[k], c[k]) * lnr(h[k], o[k]) + lnr(l[k], c[k]) * lnr(l[k], o[k]) for k in range(i - 19, i + 1)) / n
    yz = so + kk * sc + (1 - kk) * rs
    def gk(w):
        return sum(0.5 * lnr(h[k], l[k]) ** 2 - (2 * math.log(2) - 1) * lnr(c[k], o[k]) ** 2 for k in range(i - w + 1, i + 1)) / w
    g60 = gk(60)
    if g60 <= 0 or yz <= 0: return None
    return {"gapshare": gap2 / cc2, "yzratio": math.sqrt(yz) / math.sqrt(cc2 / n), "gkrel": math.sqrt(max(gk(10), 0) / g60)}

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
    F, T = [], []
    for f, t in zip(flat, tl):
        if not "2021" <= t["t"][:4] <= "2025": continue
        F.append(f); T.append(dict(t, _flat=f["pnl_pct"], _m=measures(AS[t["sym"]], IX[t["sym"]][t["t"]])))
    order = sorted(range(len(T)), key=lambda k: T[k]["t"])
    for nm in ("gapshare", "yzratio", "gkrel"):
        fl = expanding_flags([T[k]["_m"][nm] if T[k]["_m"] else None for k in order])
        for k, v in zip(order, fl): T[k]["_" + nm] = v
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T), "| with measures:", sum(bool(t["_m"]) for t in T))
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = []
    for nm in ("gapshare", "yzratio", "gkrel"):
        RULES += [(f"{nm} high", (lambda n: lambda t: t["_" + n])(nm)), (f"{nm} low", (lambda n: lambda t: not t["_" + n])(nm))]
    E = {}
    for nm, k in RULES:
        U = [t for t in T if k(t)]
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
    rng = random.Random(247); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 6 skip rules + 1 tilt = 7 (run 247)")

if __name__ == "__main__":
    main()
