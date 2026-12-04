"""Lab run 136 (2026-12-04): per-stock dynamic volume-return relation (web idea: Llorente, Michaely, Saar & Wang,
RFS 2002). C2 in R[t+1] = c0 + c1*R[t] + c2*R[t]*V[t]: negative = the stock's heavy-volume moves tend to reverse,
positive = they tend to continue. V = log volume minus its prior 200-day mean (no shares-outstanding data).
Used as a conditioner of the live setup and as a stand-alone sleeve. Rules fixed before the first run; 2026 sealed."""
import statistics, random
import numpy as np
import lab, sweep, challenger, research, market
import portfolio_test as PT
from sweep import sim

END = "2026"

def vdetrend(vol, span=200):
    """V[i] = ln(vol[i]) - mean ln(vol[i-span:i]); None until `span` prior days exist."""
    lv = np.log(np.maximum(np.asarray(vol, float), 1.0)); cs = np.concatenate([[0.0], np.cumsum(lv)])
    return [None if i < span else float(lv[i] - (cs[i] - cs[i - span]) / span) for i in range(len(lv))]

def c2_series(close, vol, window=250, span=200, mkt=None):
    """c1, c2 per day i, fitted on the `window` pairs (R[s], R[s+1]) with s+1 <= i, so nothing after day i is used.
    mkt: optional market closes aligned with `close`; returns are then in excess of the market."""
    c = np.asarray(close, float); R = np.zeros(len(c)); R[1:] = c[1:] / c[:-1] - 1
    if mkt is not None:
        m = np.asarray(mkt, float); R[1:] -= m[1:] / m[:-1] - 1
    V = vdetrend(vol, span); out = [None] * len(c)
    first = max(span, 1)
    for i in range(first + window, len(c)):
        s = np.arange(i - window, i)
        x1 = R[s]; x2 = R[s] * np.array([V[k] for k in s]); y = R[s + 1]
        X = np.column_stack([np.ones(window), x1, x2])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        out[i] = (float(b[1]), float(b[2]))
    return out, R, V

def build(AS, spy, window=250, excess=False, span=200):
    """(sym, date) -> dict(c1, c2, r, v) for single stocks."""
    sc = {b["t"][:10]: b["c"] for b in spy}; F = {}
    for sym, A in AS.items():
        if sym not in market.SECTOR_OF: continue
        mkt = [sc.get(d[:10]) for d in A["t"]] if excess else None
        if mkt is not None:
            for k in range(len(mkt)):
                if mkt[k] is None: mkt[k] = mkt[k - 1] if k else A["c"][0]
        co, R, V = c2_series(A["c"], A["v"], window, span, mkt=mkt)
        for i, b in enumerate(co):
            if b: F[(sym, A["t"][i])] = dict(c1=b[0], c2=b[1], r=float(R[i]), v=V[i], i=i)
    return F

def pf(T): return research.stat(T)["pf_pct"] if T else None

def row(name, T):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    a = [t for t in tt if t["t"][:4] <= "2023"]; b = [t for t in tt if t["t"][:4] >= "2024"]
    yrs = " ".join(f"{pf([t for t in tt if t['t'][:4] == y])}({sum(t['t'][:4] == y for t in tt)})" for y in ("2021", "2022", "2023", "2024", "2025"))
    print(f"{name:40} n={P['n']:4} win={P['win']:5} pf={P['pf_pct']:5} ret={P['ret_pct']:6} dd={P['mdd']:4} | {pf(a)} / {pf(b)} | {yrs}", flush=True)
    return P

def raw_test(AS, F, hold):
    """all stock days with a heavy-volume (V>0) fall of >= 1.5 x its 60d stdev: forward `hold`-day % return minus the
    all-stock average of the same date, split by the sign of c2."""
    rows = []; base = {}
    for (sym, d), f in F.items():
        A = AS[sym]; i = f["i"]
        if i + hold >= len(A["c"]) or A["t"][i + hold][:4] >= END: continue
        fw = (A["c"][i + hold] / A["c"][i] - 1) * 100; base.setdefault(d, []).append(fw); rows.append((sym, d, i, f, fw))
    base = {d: statistics.mean(v) for d, v in base.items()}
    for half, lo, hi in (("2020-23", "2020", "2023"), ("2024-25", "2024", "2025")):
        for lab_, cond in (("c2<0", lambda f: f["c2"] < 0), ("c2>=0", lambda f: f["c2"] >= 0)):
            x = []
            for sym, d, i, f, fw in rows:
                if not (lo <= d[:4] <= hi) or f["v"] <= 0 or i < 61: continue
                c = AS[sym]["c"]; sd = statistics.pstdev([c[k] / c[k - 1] - 1 for k in range(i - 60, i)])
                if f["r"] <= -1.5 * sd and cond(f): x.append(fw - base[d])
            print(f"  fwd {hold:2}d {half} {lab_:6} n={len(x):5} mean excess {statistics.mean(x):+.3f}%")

def persistence(AS, F, window=250):
    """correlation of c2 with the same stock's c2 `window` days later (non-overlapping fits)."""
    a, b = [], []
    for (sym, d), f in F.items():
        A = AS[sym]; i = f["i"]
        if i % 63 or i + window >= len(A["t"]) or A["t"][i + window][:4] >= END: continue
        g = F.get((sym, A["t"][i + window]))
        if g: a.append(f["c2"]); b.append(g["c2"])
    return round(float(np.corrcoef(a, b)[0, 1]), 3), len(a)

def sleeve(AS, ctx, F, cond, hold=5, stop=4.0, drop=1.5):
    out = []
    for (sym, d), f in F.items():
        if not ("2021" <= d[:4] < END) or f["v"] <= 0 or not cond(f): continue
        A = AS[sym]; i = f["i"]; c = A["c"]
        if i < 61 or i >= len(c) - 2: continue
        sd = statistics.pstdev([c[k] / c[k - 1] - 1 for k in range(i - 60, i)])
        if sd <= 0 or f["r"] > -drop * sd or not PT.gate_ok(ctx, d, "long", "spy200"): continue
        r = sim(A, i, "long", stop, "none", hold)
        if r: r.update(sym=sym, t_exit=r["te"], score=-f["r"] / sd, side="long", rule="lmsw"); out.append(r)
    return sorted(out, key=lambda t: (t["t"], t["sym"]))

def main():
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; PT.gate_ok = challenger.gate2
    print("data through", spy[-1]["t"][:10], "(2026 dropped)")
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if "2021" <= t["t"][:4] < END]
    F = build(AS, spy); FX = build(AS, spy, excess=True)
    vals = [f["c2"] for (s, d), f in F.items() if d[:4] < END]
    print(f"c2 stock-days {len(vals)}, share negative {sum(v < 0 for v in vals) / len(vals):.2f}, median {statistics.median(vals):.4f}")
    print("c2 persistence (corr, pairs) raw", persistence(AS, F), "excess", persistence(AS, FX))
    print("-- raw predictive test, no portfolio")
    for h in (1, 5): raw_test(AS, F, h)

    bydate = {}
    for (s, d), f in F.items(): bydate.setdefault(d, []).append(f["c2"])
    med = {d: statistics.median(v) for d, v in bydate.items()}
    row("LIVE ref (tilted)", live); row("LIVE ref (flat)", flat)
    for nm, G in (("raw", F), ("excess", FX)):
        miss = sum((t["sym"], t["t"]) not in G for t in live)
        print(f"== {nm} returns; live signals without c2: {miss} of {len(live)}")
        L = [t for t in live if (t["sym"], t["t"]) in G]; Fl = [t for t in flat if (t["sym"], t["t"]) in G]
        g = lambda t: G[(t["sym"], t["t"])]
        row("reference on covered signals", L)
        row("keep c2<0" + (" (PRIMARY)" if nm == "raw" else ""), [t for t in L if g(t)["c2"] < 0])
        row("complement c2>=0", [t for t in L if g(t)["c2"] >= 0])
        row("flat size: keep c2<0", [t for t in Fl if g(t)["c2"] < 0])
        row("size 1.25x c2<0 else 0.75x", [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if g(t)["c2"] < 0 else .75)) for t in L])
        row("rank priority by most negative c2", [dict(t, score=-g(t)["c2"]) for t in L])
        if nm == "raw":
            row("keep c2 below that day's median", [t for t in L if g(t)["c2"] < med[t["t"]]])
            row("keep predicted next day > 0 (c1 r + c2 r v)", [t for t in L if g(t)["c1"] * g(t)["r"] + g(t)["c2"] * g(t)["r"] * g(t)["v"] > 0])
    for w in (125, 375):
        G = build(AS, spy, window=w)
        L = [t for t in live if (t["sym"], t["t"]) in G]
        print(f"== window {w}"); row("reference on covered signals", L); row("keep c2<0", [t for t in L if G[(t['sym'], t['t'])]["c2"] < 0])

    # coverage check, added after the first run: the cache starts 2020-07, so 200+250 days leaves no 2021 signals
    for w, sp in ((125, 60), (250, 60)):
        G = build(AS, spy, window=w, span=sp)
        L = [t for t in live if (t["sym"], t["t"]) in G]
        print(f"== short warm-up: window {w}, volume mean {sp}")
        row("reference on covered signals", L); row("keep c2<0", [t for t in L if G[(t['sym'], t['t'])]["c2"] < 0])
        row("complement c2>=0", [t for t in L if G[(t['sym'], t['t'])]["c2"] >= 0])

    print("== stand-alone sleeve: fall >=1.5 sd on above-average volume, SPY>200d, hold 5, 4 ATR")
    for nm, cond in (("sleeve c2<0 (PRIMARY sleeve)", lambda f: f["c2"] < 0), ("control c2>=0", lambda f: f["c2"] >= 0),
                     ("control no c2 filter", lambda f: True)):
        T = sleeve(AS, ctx, F, cond); row(nm, T)
        row("  champion + " + nm.split(" (")[0], live + T)

if __name__ == "__main__":
    main()
