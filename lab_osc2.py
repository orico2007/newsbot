"""Lab run 270 (2026-12-20): KST / STOCHASTIC RSI / PVT / KLINGER / PARABOLIC SAR as conditioners of the champion's dips (own idea; grep for KST / StochRSI / PVT / Klinger / Parabolic found nothing).
Flag = measure above the EXPANDING median of earlier signals; 10 skip rules, pick on 2021-23, confirm 2024-25, 1.25x/0.75x tilt. 2026 sealed.
Usage: python3 lab_osc2.py"""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

NAMES = ("kst", "stochrsi", "pvt", "klinger", "psar")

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

def measures(A, i):
    """Bars up to i only. kst = Pring KST (ROC10/15/20/30 smoothed 10/10/10/15, weights 1-4); stochrsi = (RSI14 - min14)/(max14 - min14);
    pvt = 20-bar change of Price-Volume Trend / (20d avg volume); klinger = (EMA34-EMA55 of volume force)/avg volume;
    psar = (close - Parabolic SAR)/close (SAR 0.02/0.2 run over the last 120 bars)."""
    if i < 130: return None
    h, l, c, v = A["h"], A["l"], A["c"], A["v"]
    cl = c[i - 119:i + 1]
    def roc(n): return [cl[k] / cl[k - n] - 1 for k in range(30, len(cl))]
    r = [roc(10), roc(15), roc(20), roc(30)]
    sm = [10, 10, 10, 15]
    kst = sum(w * sum(x[-s:]) / s for w, x, s in zip((1, 2, 3, 4), r, sm))
    rs = rsi_series(c[i - 60:i + 1]); w14 = rs[-14:]
    sr = (rs[-1] - min(w14)) / (max(w14) - min(w14)) if max(w14) > min(w14) else 0.5
    av = sum(v[i - 19:i + 1]) / 20 or 1.0
    pv = 0.0; pvt = []
    for k in range(i - 39, i + 1):
        pv += v[k] * (c[k] / c[k - 1] - 1); pvt.append(pv)
    pvt20 = (pvt[-1] - pvt[-21]) / av
    vf = []
    for k in range(i - 99, i + 1):
        tr = (h[k] + l[k] + c[k]) > (h[k - 1] + l[k - 1] + c[k - 1])
        vf.append(v[k] if tr else -v[k])
    kl = (ema(vf, 34)[-1] - ema(vf, 55)[-1]) / av
    up = True; af = 0.02; ep = h[i - 119]; sar = l[i - 119]
    for k in range(i - 118, i + 1):
        sar = sar + af * (ep - sar)
        if up:
            if l[k] < sar: up = False; sar = ep; ep = l[k]; af = 0.02
            elif h[k] > ep: ep = h[k]; af = min(af + 0.02, 0.2)
        else:
            if h[k] > sar: up = True; sar = ep; ep = h[k]; af = 0.02
            elif l[k] < ep: ep = l[k]; af = min(af + 0.02, 0.2)
    return {"kst": kst, "stochrsi": sr, "pvt": pvt20, "klinger": kl, "psar": (c[i] - sar) / c[i]}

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
    rng = random.Random(270); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 10 skip rules + 1 tilt = 11 (run 270)")

if __name__ == "__main__":
    main()
