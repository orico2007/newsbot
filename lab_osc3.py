"""Lab run 273 (2026-12-21): BALANCE OF POWER / HULL MA / TAIL RATIO / GINI / LAGUERRE RSI as conditioners of the champion's dips (own idea; grep for Balance of Power / Hull / tail ratio / Gini / Laguerre found nothing).
Flag = measure above the EXPANDING median of earlier signals; 10 skip rules, pick on 2021-23, confirm 2024-25, 1.25x/0.75x tilt. 2026 sealed.
Usage: python3 lab_osc3.py"""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

NAMES = ("bop", "hull", "tail", "gini", "lag")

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
    """Bars up to i only. bop = mean of (c-o)/(h-l) over 20 bars (Balance of Power); hull = close / Hull MA(20) - 1;
    tail = 95th pct / |5th pct| of the last 60 daily returns; gini = Gini of |daily return| over 60 bars (concentration of the move);
    lag = Ehlers Laguerre RSI (gamma 0.5) at bar i."""
    if i < 130: return None
    o, h, l, c = A["o"], A["h"], A["l"], A["c"]
    bop = statistics.mean((c[k] - o[k]) / (h[k] - l[k]) if h[k] > l[k] else 0.0 for k in range(i - 19, i + 1))
    raw = []
    for k in range(i - 40, i + 1):
        raw.append(2 * wma(c[:k + 1], 10) - wma(c[:k + 1], 20))
    hull = c[i] / wma(raw, 4) - 1
    r = sorted(c[k] / c[k - 1] - 1 for k in range(i - 59, i + 1))
    p95, p5 = r[int(0.95 * 59)], r[int(0.05 * 59)]
    tail = p95 / abs(p5) if p5 < 0 else 5.0
    ab = sorted(abs(c[k] / c[k - 1] - 1) for k in range(i - 59, i + 1))
    n = len(ab); tot = sum(ab) or 1.0
    gini = (2 * sum((j + 1) * v for j, v in enumerate(ab)) / (n * tot)) - (n + 1) / n
    g = 0.5; L0 = L1 = L2 = L3 = 0.0
    for k in range(i - 99, i + 1):
        p0 = L0; L0 = (1 - g) * c[k] + g * L0
        p1 = L1; L1 = -g * L0 + p0 + g * L1
        p2 = L2; L2 = -g * L1 + p1 + g * L2
        L3 = -g * L2 + p2 + g * L3
    cu = max(L0 - L1, 0) + max(L1 - L2, 0) + max(L2 - L3, 0)
    cd = max(L1 - L0, 0) + max(L2 - L1, 0) + max(L3 - L2, 0)
    lag = cu / (cu + cd) if cu + cd else 0.5
    return {"bop": bop, "hull": hull, "tail": tail, "gini": gini, "lag": lag}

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
    rng = random.Random(273); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 10 skip rules + 1 tilt = 11 (run 273)")

if __name__ == "__main__":
    main()
