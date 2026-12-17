"""Lab run 243 (2026-12-17): SUPPORT LEVELS from confirmed swing pivots (own idea; grep of the log for pivot low / support level /
resistance found only Donchian, pocket pivots and run 171's "broke the last swing low" skip). Do dips that land on a price
the market turned at before bounce better? Backtest only.
Rules fixed before the first run (2026 sealed for every choice; entries 2021-2025):
 pivot low/high: a low/high that is the extreme of 5 bars each side, confirmed before the signal bar, at most 120 bars old.
 support touch: signal-day low within 0.5 ATR of a pivot low. polarity touch: within 0.5 ATR of an old pivot high that a
 later close (before the signal bar) had broken above.
 conditioner: champion trades with / without support, polarity, either = 6 skip rules; pick on 2021-23 PF, confirm 2024-25,
 then 1.25x/0.75x tilt. sleeves: low within 0.25 ATR of the level, close above the level and above the open, close>SMA200,
 SPY>200d, champion exit (7 bars, 4 ATR, prior-high close): pivot low, broken pivot high, either with vol60>=1.75%.
Usage: python3 lab_support.py"""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim, trend_ok
from lab_52wh import row
from lab_retrace import tilt

W, LOOK = 5, 120

def pivots(x, pick, w=W):
    """indices k whose value is the min/max (pick) of x[k-w .. k+w]."""
    return [k for k in range(w, len(x) - w) if x[k] == pick(x[k - w:k + w + 1])]

def levels(A, i, lows, highs, look=LOOK, w=W):
    """(pivot-low prices, broken pivot-high prices) known before bar i: confirmed by bar i-1, no older than look bars."""
    ok = lambda k: i - look <= k <= i - 1 - w
    S = [A["l"][k] for k in lows if ok(k)]
    R = [A["h"][k] for k in highs if ok(k) and max(A["c"][k + 1:i]) > A["h"][k]]
    return S, R

def touches(low, lv, atr, width):
    return any(abs(low - p) <= width * atr for p in lv)

def sleeve(AS, ctx, piv, kind, hv=False, width=0.25, cool=3):
    out = []
    for sym, A in AS.items():
        c, l, o, n = A["c"], A["l"], A["o"], len(A["c"]); cd = 0
        for i in range(205, n - 1):
            if i < cd or not "2021" <= A["t"][i][:4] <= "2025": continue
            if not trend_ok(A, i, "long", "s200") or not challenger.gate2(ctx, A["t"][i], "long", "spy200"): continue
            atr = A["atr"][i]
            if not atr or atr / c[i] > 0.06 or c[i] <= o[i]: continue
            if hv:
                v = challenger.vol60(A, i)
                if v is None or v < 1.75: continue
            S, R = levels(A, i, *piv[sym])
            lv = {"low": S, "high": R, "either": S + R}[kind]
            if any(abs(l[i] - p) <= width * atr and c[i] > p for p in lv): out.append((sym, i)); cd = i + cool
    return out

def trades(AS, sg):
    out = []
    for sym, i in sg:
        r = sim(AS[sym], i, "long", 4.0, "prevhl", 7)
        if r: r.update(sym=sym, t_exit=r["te"], score=0, side="long", rule="support"); out.append(r)
    return out

def pf(x):
    g = sum(v for v in x if v > 0); b = -sum(v for v in x if v < 0)
    return g / b if b else 99.0

def main():
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    piv = {s: (pivots(A["l"], min), pivots(A["h"], max)) for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        if not "2021" <= t["t"][:4] <= "2025": continue
        A = AS[t["sym"]]; i = IX[t["sym"]][t["t"]]; S, R = levels(A, i, *piv[t["sym"]])
        F.append(f); T.append(dict(t, _s=touches(A["l"][i], S, A["atr"][i], 0.5), _r=touches(A["l"][i], R, A["atr"][i], 0.5),
                                   _flat=f["pnl_pct"]))
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T), f"| support {sum(t['_s'] for t in T)} polarity {sum(t['_r'] for t in T)}")
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = [("with support", lambda t: t["_s"]), ("without support", lambda t: not t["_s"]),
             ("with polarity", lambda t: t["_r"]), ("without polarity", lambda t: not t["_r"]),
             ("with either", lambda t: t["_s"] or t["_r"]), ("with neither", lambda t: not (t["_s"] or t["_r"]))]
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
    rng = random.Random(243); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat, per signal): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")

    # sleeves
    pool = {}
    for sym, A in AS.items():
        for i in range(205, len(A["c"]) - 1):
            d = A["t"][i]; atr = A["atr"][i]
            if not "2021" <= d[:4] <= "2025" or not atr or atr / A["c"][i] > 0.06 or A["c"][i] <= A["o"][i]: continue
            if trend_ok(A, i, "long", "s200") and challenger.gate2(ctx, d, "long", "spy200"): pool.setdefault(d[:10], []).append((sym, i))
    champ = [u for u in tl if "2021" <= u["t"][:4] <= "2025"]
    for nm, kind, hv in (("sleeve pivot-low bounce", "low", False), ("sleeve polarity bounce", "high", False),
                         ("sleeve either, vol60>=1.75%", "either", True)):
        sg = sleeve(AS, ctx, piv, kind, hv); Q = trades(AS, sg)
        rng = random.Random(1); Q = [dict(t, score=rng.random() - 1000) for t in Q]
        P = row(nm, Q, kw, cut)
        row("   early", [t for t in Q if early(t)], kw, cut); row("   late", [t for t in Q if late(t)], kw, cut)
        row("   + champion", champ + Q, kw, cut)
        num = {}
        for sym, i in sg: d = AS[sym]["t"][i][:10]; num[d] = num.get(d, 0) + 1
        null = []
        for s in range(300):
            r2 = random.Random(s); pk = []
            for d, m in num.items():
                p = pool[d]
                if hv: p = [(a, i) for a, i in p if (challenger.vol60(AS[a], i) or 0) >= 1.75]
                pk += r2.sample(p, min(m, len(p)))
            R = [dict(t, score=r2.random()) for t in trades(AS, pk)]
            X = lab.portfolio(R, **kw); null.append((X["pf_pct"], X["ret_pct"]))
        print(f"   placebo (random up-day trend stocks, same days/counts): PF beats {100 * sum(x[0] < P['pf_pct'] for x in null) / len(null):.0f}% "
              f"(median {statistics.median(x[0] for x in null):.2f}), return beats {100 * sum(x[1] < P['ret_pct'] for x in null) / len(null):.0f}% "
              f"(median {statistics.median(x[1] for x in null):.1f}%)", flush=True)
    print("variants tried: 6 skip rules + 1 tilt + 3 sleeves = 10 (run 243)")

if __name__ == "__main__":
    main()
