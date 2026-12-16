"""Lab run 237 (2026-12-16): Perry Kaufman's GAP MOMENTUM (TASC 2024.01; web idea; grep for gap momentum found nothing).
gap = open - prior close. ratio = 100 x (sum of up gaps) / (sum of |down gaps|) over 40 sessions; signal = 20-day average
of the ratio. Published long-only rule: buy when the signal rises, sell when it falls. The source page adds the ratio into a
cumulative series first; with positive ratios that series can only rise, so the average of the ratio itself is used.
Rules fixed before the first run (2026 sealed for every choice): 3 stock sleeves (turn up = buy at the close, turn down = sell
at the close, 3 ATR stop, max 60 sessions; plain / SPY>200d / SPY>200d + close>SMA50>SMA200), 1 SPY timing rule, 6 skip
filters on champion dips (stock or SPY signal rising/falling, ratio below/above the median) picked on 2021-23 PF, confirmed
2024-25, then the pick as a 1.25x/0.75x tilt. 11 variants. Backtest only. Usage: python3 lab_gapmom.py"""
import datetime, statistics
import lab, sweep, challenger
from sweep import SLIP
from lab_52wh import row
from lab_retrace import tilt

N, S, STOP, HOLD = 40, 20, 3.0, 60

def gap_momentum(o, c, n=N, s=S):
    """(ratio, signal) lists; None until there is enough history. No down gap in the window: ratio None."""
    g = [0.0] + [o[k] - c[k - 1] for k in range(1, len(c))]
    ratio = [None] * len(c); sig = [None] * len(c)
    for i in range(n, len(c)):
        w = g[i - n + 1:i + 1]; dn = -sum(x for x in w if x < 0)
        ratio[i] = 100 * sum(x for x in w if x > 0) / dn if dn > 0 else None
    for i in range(n + s - 1, len(c)):
        w = ratio[i - s + 1:i + 1]
        if None not in w: sig[i] = sum(w) / s
    return ratio, sig

def state(sig, i):
    """1 rising, 0 not rising, None unknown (decided with the close of bar i)."""
    if i < 1 or sig[i] is None or sig[i - 1] is None: return None
    return 1 if sig[i] > sig[i - 1] else 0

def trade(A, sig, i, stop_k=STOP, maxhold=HOLD):
    c, o, l = A["c"], A["o"], A["l"]; atr = A["atr"][i]; last = min(len(c) - 1, i + maxhold)
    if not atr or last <= i: return None
    entry = c[i] * (1 + SLIP / 100); stop = entry - stop_k * atr; px, je = None, last
    for j in range(i + 1, last + 1):
        if o[j] <= stop: px, je = o[j], j; break
        if l[j] <= stop: px, je = stop, j; break
        if state(sig, j) == 0: px, je = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "te": A["t"][je], "t_exit": A["t"][je], "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": je - i}

def sleeve(AS, ctx, G, gate=False, trend=False):
    out = []
    for sym, A in AS.items():
        ratio, sig = G[sym]; busy = 0
        for i in range(260, len(A["c"]) - 2):
            if i < busy or state(sig, i) != 1 or state(sig, i - 1) != 0: continue
            if gate and not challenger.gate2(ctx, A["t"][i], "long", "spy200"): continue
            if trend and not (A["s50"][i] and A["s200"][i] and A["c"][i] > A["s50"][i] > A["s200"][i]): continue
            r = trade(A, sig, i)
            if not r: continue
            # score far below the champion's so that in a shared book the champion's signals get the slots first
            r.update(sym=sym, side="long", rule="gapmom", score=ratio[i] - 1e6); out.append(r); busy = i + r["held"] + 1
    return out

def timing(dates, c, sig, years):
    """(return %, max drawdown %, days long %) of holding the index only while the signal rises, vs buy and hold."""
    eq = bh = peak = pb = 1.0; dd = db = 0.0; pos = 0; inn = n = 0
    for i in range(1, len(c)):
        new = 1 if state(sig, i - 1) == 1 else 0
        if dates[i][:4] not in years: pos = 0; continue
        r = c[i] / c[i - 1] - 1
        eq *= 1 + new * r - (SLIP / 100 if new != pos else 0); bh *= 1 + r; pos = new; inn += new; n += 1
        peak = max(peak, eq); pb = max(pb, bh); dd = max(dd, 1 - eq / peak); db = max(db, 1 - bh / pb)
    return (eq - 1) * 100, dd * 100, 100 * inn / max(1, n), (bh - 1) * 100, db * 100

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    G = {s: gap_momentum(A["o"], A["c"]) for s, A in AS.items()}
    sc, so, sd = [b["c"] for b in spy], [b["o"] for b in spy], [b["t"][:10] for b in spy]
    sr, ss = gap_momentum(so, sc); SI = {d: i for i, d in enumerate(sd)}
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion trades:", len(tl))
    row("CHAMPION (tilted)", tl, kw, cut)

    print("\n== SPY timing ==")
    for nm, ys in (("2020-23", ("2020", "2021", "2022", "2023")), ("2024-25", ("2024", "2025")), ("2026", ("2026",))):
        r, dd, inn, bh, db = timing(sd, sc, ss, ys)
        print(f"{nm}: timing ret={r:+.1f}% mdd={dd:.1f} long {inn:.0f}% of days | buy&hold ret={bh:+.1f}% mdd={db:.1f}")

    print("\n== stock sleeves ==")
    for nm, kwargs in (("plain", {}), ("SPY>200d", dict(gate=True)), ("SPY>200d + uptrend", dict(gate=True, trend=True))):
        T = sleeve(AS, ctx, G, **kwargs)
        print(f"{nm}: raw signals {len(T)}, avg {statistics.mean(t['pnl_pct'] for t in T):+.2f}%, bars held {statistics.mean(t['held'] for t in T):.1f}")
        row("sleeve " + nm, T, kw, cut)
        row("  early 21-23", [t for t in T if early(t)], kw, cut); row("  late 24-25", [t for t in T if late(t)], kw, cut)
        row("  + champion", tl + T, kw, cut)

    print("\n== champion conditioners ==")
    F, T = [], []
    for f, t in zip(flat, tl):
        i = IX[t["sym"]][t["t"]]; ratio, sig = G[t["sym"]]; j = SI.get(t["t"])
        a, b = state(sig, i), state(ss, j) if j is not None else None
        if a is None or b is None: continue
        F.append(f); T.append(dict(t, _s=a, _m=b, _r=ratio[i]))
    med = statistics.median(t["_r"] for t in T)
    print("trades with feature:", len(T), "of", len(tl), "| median ratio", round(med, 1))
    RULES = [("skip stock signal falling", lambda t: t["_s"] == 1), ("skip stock signal rising", lambda t: t["_s"] == 0),
             ("skip SPY signal falling", lambda t: t["_m"] == 1), ("skip SPY signal rising", lambda t: t["_m"] == 0),
             ("skip low ratio half", lambda t: t["_r"] > med), ("skip high ratio half", lambda t: t["_r"] <= med)]
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    E = {}
    for nm, k in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and k(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and k(t)], kw, cut)
        row("full  " + nm, [t for t in T if k(t)], kw, cut)
    pick = max(E, key=E.get); k = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, k)
    row("TILT 1.25/0.75 on early pick", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 3 sleeves + 1 SPY timing + 6 skip rules + 1 tilt = 11 (run237)")
