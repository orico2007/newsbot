"""Lab run 263 (2026-12-19): HEIKIN-ASHI candle state as a conditioner of the champion's dips (own idea; grep for Heikin found nothing).
Flag = measure above the EXPANDING median of earlier signals; 6 skip rules, pick on 2021-23, confirm 2024-25, 1.25x/0.75x tilt. 2026 sealed.
Usage: python3 lab_ha.py"""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

def ha_series(A, i):
    o, h, l, c = A["o"], A["h"], A["l"], A["c"]
    ho = (o[i - 60] + c[i - 60]) / 2
    out = []
    for k in range(i - 59, i + 1):
        hc = (o[k] + h[k] + l[k] + c[k]) / 4
        ho = (ho + (out[-1][1] if out else hc)) / 2 if out else (ho + hc) / 2
        out.append((ho, hc, max(h[k], ho, hc), min(l[k], ho, hc)))
    return out

def measures(A, i):
    """Heikin-Ashi state at the signal bar (bars up to i only): hastreak = consecutive bearish HA candles,
    hanowick = last HA candle bearish with no upper wick (strong down-trend candle), hacolor = last HA candle bearish."""
    if i < 61: return None
    ha = ha_series(A, i)
    st = 0
    for ho, hc, hh, hl in reversed(ha):
        if hc < ho: st += 1
        else: break
    ho, hc, hh, hl = ha[-1]
    return {"hastreak": st, "hanowick": 1.0 if (hc < ho and hh - ho <= 1e-9 * ho) else 0.0, "hacolor": 1.0 if hc < ho else 0.0}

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
    for nm in ("hastreak", "hanowick", "hacolor"):
        fl = expanding_flags([T[k]["_m"][nm] if T[k]["_m"] else None for k in order])
        for k, v in zip(order, fl): T[k]["_" + nm] = v
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T), "| with measures:", sum(bool(t["_m"]) for t in T))
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = []
    for nm in ("hastreak", "hanowick", "hacolor"):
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
    rng = random.Random(263); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 6 skip rules + 1 tilt = 7 (run 263)")

if __name__ == "__main__":
    main()
