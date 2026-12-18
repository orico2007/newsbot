"""Lab run 250 (2026-12-18): DAYLIGHT-SAVING CLOCK CHANGE weeks and DECEMBER TAX-LOSS window as conditioners of the champion dips (web idea: Kamstra, Kramer & Levi 2000 "Losing sleep at the market: the daylight saving anomaly", AER; claim: weak Monday returns after clock changes). Derived from lab_halloween.py. Date-only rules, no look-ahead. 2026 sealed.
Usage: python3 lab_dst.py"""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row as _row

def row(nm, T, kw, cut):
    if len(T) < 5:
        print(f"{nm:42} n_signals={len(T)} (too few to simulate)"); return {"n": 0, "pf_pct": 0}
    return _row(nm, T, kw, cut)
from lab_retrace import tilt


def nth_sunday(y, m, n):
    d = datetime.date(y, m, 1); d += datetime.timedelta(days=(6 - d.weekday()) % 7)
    return d + datetime.timedelta(days=7 * (n - 1))

def dst_days(y):
    """(spring, fall) US clock-change Sundays: 2nd Sunday of March, 1st Sunday of November."""
    return nth_sunday(y, 3, 2), nth_sunday(y, 11, 1)

def since_change(date, which):
    """calendar days since the latest clock change of kind which ('spring'/'fall'/'any'); None if before the first."""
    d = datetime.date.fromisoformat(date[:10]); best = None
    for y in (d.year - 1, d.year):
        sp, fa = dst_days(y)
        for nm, c in (("spring", sp), ("fall", fa)):
            if which in (nm, "any") and c <= d:
                k = (d - c).days
                best = k if best is None or k < best else best
    return best

def pf(x):
    g = sum(v for v in x if v > 0); b = -sum(v for v in x if v < 0)
    return g / b if b else 99.0

def main():
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    F, T = [], []
    for f, t in zip(flat, tl):
        if not "2021" <= t["t"][:4] <= "2025": continue
        F.append(f); T.append(dict(t, _flat=f["pnl_pct"], _age=t["t"][:10]))
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T))
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    inw = lambda t, w: (lambda k: k is not None and k <= 6)(since_change(t["_age"], w))
    RULES = [("clock-change week any", lambda t: inw(t, "any")), ("spring week", lambda t: inw(t, "spring")), ("fall week", lambda t: inw(t, "fall")),
             ("Dec1-14 tax-loss", lambda t: "12-01" <= t["_age"][5:] <= "12-14")]
    E = {}
    for nm, k in RULES:
        U = [t for t in T if k(t)]; x = [t["_flat"] for t in U]
        print(f"  {nm}: per signal flat n={len(x)} avg={statistics.mean(x) if x else 0:+.2f}% PF={pf(x):.2f}")
        P = row("early " + nm, [t for t in U if early(t)], kw, cut); E[nm] = P["pf_pct"] if P["n"] >= 30 else 0
        row("late  " + nm, [t for t in U if late(t)], kw, cut)
        row("full  " + nm, U, kw, cut)
    pick = max(E, key=E.get); k = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, k)
    row("TILT 1.25/0.75 on early pick", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    rng = random.Random(250); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 4 skip rules + 1 tilt = 5 (run 250)")

if __name__ == "__main__":
    main()
