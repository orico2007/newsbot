"""Lab run 277 (2026-12-21): DEMARKER / VERTICAL HORIZONTAL FILTER / TRIX / ELDER BULL POWER / CHAIKIN OSCILLATOR as conditioners of the champion's dips (own idea; grep for DeMarker / VHF / Elder / Chaikin found nothing or one mention).
Flag = measure above the EXPANDING median of earlier signals; 10 skip rules, pick on 2021-23, confirm 2024-25, 1.25x/0.75x tilt. 2026 sealed.
Usage: python3 lab_osc3.py"""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

NAMES = ("dem", "vhf", "trix", "bull", "chaikin")

def ema(x, n):
    k = 2 / (n + 1); e = x[0]; out = []
    for v in x:
        e = e + k * (v - e); out.append(e)
    return out

def sma(x, n): return sum(x[-n:]) / n

def rsi_series(c, n=14):
    g = l = None; out = []
    for k in range(1, len(c)):
        d = c[k] - c[k - 1]; u, w = max(d, 0), max(-d, 0)
        if g is None: g, l = u, w
        else: g = (g * (n - 1) + u) / n; l = (l * (n - 1) + w) / n
        out.append(100.0 if l == 0 else 100 - 100 / (1 + g / l))
    return out

def wma(x, n):
    w = list(range(1, n + 1)); seg = x[-n:]
    return sum(a * b for a, b in zip(w, seg)) / sum(w)

def measures(A, i):
    """Bars up to i only. dem = DeMarker(14); vhf = Vertical Horizontal Filter(28) (trendiness: range / sum|changes|);
    trix = 1-bar % change of triple-EMA(15) of close; bull = Elder bull power (high - EMA13) / close;
    chaikin = Chaikin oscillator (EMA3 - EMA10 of the accumulation/distribution line) / 20d avg volume."""
    if i < 130: return None
    o, h, l, c, v = A["o"], A["h"], A["l"], A["c"], A["v"]
    up = [max(h[k] - h[k - 1], 0) for k in range(i - 13, i + 1)]
    dn = [max(l[k - 1] - l[k], 0) for k in range(i - 13, i + 1)]
    dem = sum(up) / (sum(up) + sum(dn)) if sum(up) + sum(dn) else 0.5
    seg = c[i - 27:i + 1]
    den = sum(abs(seg[k] - seg[k - 1]) for k in range(1, len(seg)))
    vhf = (max(seg) - min(seg)) / den if den else 0.0
    e = ema(c[i - 120:i + 1], 15); e = ema(e, 15); e = ema(e, 15)
    trix = e[-1] / e[-2] - 1
    bull = (h[i] - ema(c[i - 60:i + 1], 13)[-1]) / c[i]
    ad = []; run = 0.0
    for k in range(i - 80, i + 1):
        mf = ((c[k] - l[k]) - (h[k] - c[k])) / (h[k] - l[k]) if h[k] > l[k] else 0.0
        run += mf * v[k]; ad.append(run)
    av = sum(v[i - 19:i + 1]) / 20
    chaikin = (ema(ad, 3)[-1] - ema(ad, 10)[-1]) / av if av else 0.0
    return {"dem": dem, "vhf": vhf, "trix": trix, "bull": bull, "chaikin": chaikin}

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
    for nm in NAMES:
        fl = expanding_flags([T[k]["_m"][nm] if T[k]["_m"] else None for k in order])
        for k, v in zip(order, fl): T[k]["_" + nm] = v
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T), "| with measures:", sum(bool(t["_m"]) for t in T))
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = []
    for nm in NAMES:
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
    rng = random.Random(277); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 10 skip rules + 1 tilt = 11 (run 277)")

if __name__ == "__main__":
    main()
