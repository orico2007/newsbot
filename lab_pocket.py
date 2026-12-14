"""Lab run 219: POCKET PIVOT (Morales & Kacher): an up day whose volume beats the biggest down-day volume of the prior 10
sessions, coming off the 10d/50d average inside an uptrend. Web idea, https://www.luxalgo.com/library/concept/pocket-pivot.md
(the page gives no exit beyond the stop and no backtest; the context rules are qualitative, so the numbers here are mine).
Backtest only. Protocol, fixed before the first run: rules below, 2026 sealed, cache 2021-25 (early 2021-23, late 2024-25),
SPY>200d, 10% x 12, 4/day, ranked by volume / biggest down-day volume.
    S1 exit: first close below SMA10, stop = pivot day's low, max 60 sessions (primary)
    S2 exit: first close below SMA50, same stop, max 60
    S3 exit: 20 sessions, stop 4 ATR
    C1/C2/C3 champion dips with / without a pivot in the prior 20 sessions, and a 1.25x/0.75x size tilt on it
    python3 lab_pocket.py"""
import random, statistics
import lab, sweep, challenger, research
import portfolio_test as PT
from sweep import SLIP
from lab_atrext import mtm, port, span
from lab_dipthermo import clip_tilt

def pivot(A, i, volume=True, ext=1.05):
    """volume ratio (today / biggest down-day volume of the prior 10) if day i is a pocket pivot, else None.
    volume=False drops the volume test (control) and returns 1.0."""
    c, v, s10, s50, s200 = A["c"], A["v"], A["s10"], A["s50"], A["s200"]
    if i < 210 or c[i] <= c[i - 1]: return None
    if not (c[i] > s200[i] and c[i] > s50[i] > s50[i - 10]): return None
    if not (c[i] > s10[i] and c[i] <= ext * s10[i]): return None                 # above the 10d, not extended
    if not (A["l"][i] <= s10[i] or A["l"][i] <= s50[i]): return None             # coming off the 10d or 50d
    if not volume: return 1.0
    down = [v[j] for j in range(i - 10, i) if c[j] < c[j - 1]]
    return v[i] / max(down) if down and max(down) > 0 and v[i] > max(down) else None

def trade(A, i, mode):
    """buy the close of i. Intraday stop (gap = the open), else exit at the close per mode. None if not finished."""
    c, o, l, n = A["c"], A["o"], A["l"], len(A["c"])
    entry = c[i] * (1 + SLIP / 100)
    stop = A["l"][i] if mode in ("s10", "s50") else entry - 4 * A["atr"][i]
    hold = 60 if mode in ("s10", "s50") else 20
    px = None
    for j in range(i + 1, min(n, i + hold + 1)):
        if o[j] <= stop: px = o[j]; break
        if l[j] <= stop: px = stop; break
        if mode in ("s10", "s50") and c[j] < A[mode][j]: px = c[j]; break
        if j == i + hold: px = c[j]
    if px is None: return None
    pnl = (px * (1 - SLIP / 100) / entry - 1) * 100
    risk = max((entry - stop) / entry * 100, 0.5)
    return {"t": A["t"][i], "te": A["t"][j], "t_exit": A["t"][j], "pnl_pct": pnl, "R": pnl / risk, "held": j - i, "side": "long"}

def sleeve(AS, ctx, mode, last="2025-12-31", volume=True, ext=1.05):
    out = []
    for sym, A in AS.items():
        for i in range(210, len(A["c"])):
            d = A["t"][i]
            if d < "2021" or d > last or not ctx["a200"].get(d): continue
            r = pivot(A, i, volume, ext)
            if r is None: continue
            t = trade(A, i, mode)
            if t and t["t_exit"] <= last: out.append(dict(t, sym=sym, score=r))
    return out

def had_pivot(A, i, back):
    return any(pivot(A, j) is not None for j in range(max(0, i - back), i))

def line(name, T):
    P = port(None, T, name); tt = P["trades"]
    for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
        s = research.stat(span(tt, a, b)); print(f"      {lbl} n={s['n']} PF={s['pf_pct']} avg={s['avg_pct']}")
    return P

def main():
    AS, ctx = sweep.load_all()
    champ = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] <= "2025"]
    line("champion", champ)
    Pc = lab.portfolio(champ, **challenger.DEF_PORT)["trades"]
    print("champion mtm ret/dd =", mtm(AS, Pc))
    S = {m: sleeve(AS, ctx, m) for m in ("s10", "s50", "t20")}
    for m, T in S.items():
        P = line(f"sleeve exit {m}", T); tt = P["trades"]
        print(f"      signals={len(T)} mtm ret/dd={mtm(AS, tt)} mean held={statistics.mean(t['held'] for t in tt):.1f}")
        X = sleeve(AS, ctx, m, volume=False)
        line(f"  control: no volume test ({m})", [dict(t, score=random.Random(t['sym'] + t['t']).random()) for t in X])
        # per signal: does the volume test add anything on top of the same price pattern?
        a, b = research.stat(T), research.stat(X)
        print(f"      per signal: pivot avg={a['avg_pct']} PF={a['pf_pct']} n={a['n']} | price pattern only avg={b['avg_pct']} PF={b['pf_pct']} n={b['n']}")
        line("  champion first + sleeve, shared slots", champ + [dict(t, score=t["score"] - 1000) for t in T])
        a_, b_ = ({f"{y}-{k:02}": 0.0 for y in range(2021, 2026) for k in range(1, 13)} for _ in range(2))
        for D, src in ((a_, Pc), (b_, tt)):
            for t in src:
                if t["t_exit"][:7] in D: D[t["t_exit"][:7]] += t["pnl_pct"] * 0.1
        print("      monthly correlation with champion:", round(statistics.correlation(list(a_.values()), list(b_.values())), 2))
        for sz in (0.05, 0.025):
            print(f"      champion + sleeve own slots {sz}: mtm ret/dd =", mtm(AS, Pc + [dict(t, size=sz) for t in tt]))
    print("\n== champion dips conditioned on a pocket pivot in the prior N sessions")
    idx = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] <= "2025"]
    for back in (20, 10, 40):
        f = [had_pivot(AS[t["sym"]], idx[t["sym"]][t["t"]], back) for t in champ]
        line(f"C1 only with pivot, {back}d", [t for t, x in zip(champ, f) if x])
        line(f"C2 only without pivot, {back}d", [t for t, x in zip(champ, f) if not x])
        line(f"C3 tilt 1.25x pivot else 0.75x, {back}d",
             [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], q["pnl_pct"], x)) for t, q, x in zip(champ, flat, f)])

if __name__ == "__main__":
    main()
