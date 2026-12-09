"""Lab run 174 (2026-12-09): TREND STRENGTH / CHOPPINESS (Wilder ADX14, Kaufman efficiency ratio ER20, and SPY's ADX14) as
skip filter / size tilt of the live champion (web idea; run 173 was own; no ADX / efficiency-ratio / choppiness feature in the log).
Web sources (unverified hypotheses, conflicting): ADX as a regime filter "low ADX = range-bound, noise dominates"
(https://algotr.substack.com/p/stop-trading-in-chop-start-using) suggests mean reversion should work best when ADX is LOW;
the Connors-style pullback literature buys dips only when ADX is HIGH (strong trend, temporary pullback).
Features at signal bar i (signal day included, all known at the close):
  adx  = Wilder ADX(14) of the stock
  er20 = |c[i]-c[i-20]| / sum_{k=i-19..i} |c[k]-c[k-1]|   (1 = straight line, 0 = pure chop)
  sadx = Wilder ADX(14) of SPY on the signal date
Pre-registered: 6 skip rules (skip low / high tercile of each) picked on 2021-23 PF of the tilted champion, confirmed on
2024-25; the early pick then tried as a 1.25x/0.75x size tilt multiplied into the live tilt, clipped 0.5-1.5x.
2026 not used for the choice. Backtest only; no live behavior."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def adx_series(h, l, c, n=14):
    """Wilder ADX(n); None until 2n-1 bars are available."""
    N = len(c); out = [None] * N
    if N < 2 * n: return out
    tr, pdm, mdm = [0.0] * N, [0.0] * N, [0.0] * N
    for k in range(1, N):
        up, dn = h[k] - h[k - 1], l[k - 1] - l[k]
        pdm[k] = up if up > dn and up > 0 else 0.0
        mdm[k] = dn if dn > up and dn > 0 else 0.0
        tr[k] = max(h[k] - l[k], abs(h[k] - c[k - 1]), abs(l[k] - c[k - 1]))
    atr, sp, sm = sum(tr[1:n + 1]), sum(pdm[1:n + 1]), sum(mdm[1:n + 1])
    dxs = []; adx = None
    for k in range(n, N):
        if k > n:
            atr = atr - atr / n + tr[k]; sp = sp - sp / n + pdm[k]; sm = sm - sm / n + mdm[k]
        pdi = 100 * sp / atr if atr > 0 else 0.0; mdi = 100 * sm / atr if atr > 0 else 0.0
        dx = 100 * abs(pdi - mdi) / (pdi + mdi) if pdi + mdi > 0 else 0.0
        if adx is None:
            dxs.append(dx)
            if len(dxs) == n: adx = sum(dxs) / n; out[k] = adx
        else:
            adx = (adx * (n - 1) + dx) / n; out[k] = adx
    return out

def eff_ratio(c, i, n=20):
    """Kaufman efficiency ratio over the last n closes ending at bar i, or None."""
    if i is None or i - n < 0: return None
    path = sum(abs(c[k] - c[k - 1]) for k in range(i - n + 1, i + 1))
    return abs(c[i] - c[i - n]) / path if path > 0 else None

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    sa = adx_series([b["h"] for b in spy], [b["l"] for b in spy], [b["c"] for b in spy])
    SADX = {b["t"][:10]: v for b, v in zip(spy, sa)}
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    ADX = {}
    F, T = [], []
    for f, t in zip(flat, tl):
        s = t["sym"]; A = AS[s]; i = IX[s].get(t["t"][:10])
        if s not in ADX: ADX[s] = adx_series(A["h"], A["l"], A["c"])
        a = ADX[s][i] if i is not None else None; e = eff_ratio(A["c"], i); m = SADX.get(t["t"][:10])
        if a is None or e is None or m is None: continue
        F.append(f); T.append(dict(t, _adx=a, _er=e, _sadx=m))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    Q = {}
    for k in ("_adx", "_er", "_sadx"):
        v = sorted(t[k] for t in T); Q[k] = (v[len(v) // 3], v[2 * len(v) // 3])
        print(f"{k} terciles {Q[k][0]:.3f}/{Q[k][1]:.3f}")
        for nm, keep in (("low", lambda t, k=k: t[k] <= Q[k][0]), ("mid", lambda t, k=k: Q[k][0] < t[k] <= Q[k][1]),
                         ("high", lambda t, k=k: t[k] > Q[k][1])):
            row(f"  bucket {k} {nm}", [t for t in T if keep(t)], kw, cut)
    RULES = []
    for k in ("_adx", "_er", "_sadx"):
        RULES.append((f"skip low {k}", lambda t, k=k: t[k] > Q[k][0]))
        RULES.append((f"skip high {k}", lambda t, k=k: t[k] <= Q[k][1]))
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    E = {}
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    for nm, keep in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and keep(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and keep(t)], kw, cut)
        row("full  " + nm, [t for t in T if keep(t)], kw, cut)
    pick = max(E, key=E.get); keep = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, keep)
    row("TILT 1.25/0.75 on early pick (clipped with live tilt)", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 6 skip rules + 1 tilt = 7 (run174)")
    import sys
    if "posthoc" in sys.argv:  # POST-HOC (chosen after seeing results): SPY ADX runner-up, 3 more variants
        sk = lambda t: t["_sadx"] > Q["_sadx"][0]
        TS = tilt(F, T, sk)
        row("POSTHOC tilt SPY ADX > low tercile", TS, kw, cut)
        for en, f in (("early", early), ("late", late)):
            row(f"POSTHOC tilt SPY ADX, {en}", [u for u, t in zip(TS, T) if f(t)], kw, cut)
        for th in (15, 20):
            row(f"POSTHOC skip SPY ADX <= {th}", [t for t in T if t["_sadx"] > th], kw, cut)
        print("post-hoc variants: 3 (total this run 10)")
