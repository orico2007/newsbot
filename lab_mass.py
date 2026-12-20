"""Lab run 265 (2026-12-19): MASS INDEX / QSTICK / EASE OF MOVEMENT as a conditioner of the champion's dips (own idea; grep for Mass Index / Qstick / Ease of Movement found nothing).
Flag = measure above the EXPANDING median of earlier signals; 6 skip rules, pick on 2021-23, confirm 2024-25, 1.25x/0.75x tilt. 2026 sealed.
Usage: python3 lab_mass.py"""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

def ema(x, n):
    k = 2 / (n + 1); e = x[0]; out = []
    for v in x:
        e = e + k * (v - e); out.append(e)
    return out

def measures(A, i):
    """Bars up to i only. massidx = Mass Index (25-bar sum of EMA9(range)/EMA9(EMA9(range))); qstick = mean (close-open)/close over 8 bars;
    eom = 14-bar mean Ease of Movement ((mid move)/(volume/1e6 / range)), scaled by price."""
    if i < 80: return None
    h, l, o, c, v = A["h"], A["l"], A["o"], A["c"], A["v"]
    rg = [h[k] - l[k] for k in range(i - 79, i + 1)]
    e1 = ema(rg, 9); e2 = ema(e1, 9)
    mi = sum(e1[k] / e2[k] for k in range(len(rg) - 25, len(rg)) if e2[k] > 0)
    qs = sum((c[k] - o[k]) / c[k] for k in range(i - 7, i + 1)) / 8
    eo = []
    for k in range(i - 13, i + 1):
        r = h[k] - l[k]
        if r <= 0 or v[k] <= 0: continue
        mv = ((h[k] + l[k]) - (h[k - 1] + l[k - 1])) / 2
        eo.append((mv / c[k]) / ((v[k] / 1e6) / r * 1.0 / c[k] * c[k] / c[k]) if False else (mv / c[k]) / (v[k] / 1e6 / (r / c[k])))
    eom = sum(eo) / len(eo) if eo else 0.0
    return {"massidx": mi, "qstick": qs, "eom": eom}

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
    for nm in ("massidx", "qstick", "eom"):
        fl = expanding_flags([T[k]["_m"][nm] if T[k]["_m"] else None for k in order])
        for k, v in zip(order, fl): T[k]["_" + nm] = v
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T), "| with measures:", sum(bool(t["_m"]) for t in T))
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = []
    for nm in ("massidx", "qstick", "eom"):
        RULES += [(f"{nm} high", (lambda n: lambda t: t["_" + n])(nm)), (f"{nm} low", (lambda n: lambda t: not t["_" + n])(nm))]
    E = {}
    for nm, k in RULES:
        U = [t for t in T if k(t)]
        if len(U) < 10: print(f"  {nm}: only {len(U)} signals, skipped"); E[nm] = 0; continue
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
    rng = random.Random(265); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 6 skip rules + 1 tilt = 7 (run 265)")

if __name__ == "__main__":
    main()
