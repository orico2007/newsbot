"""Lab run 143: how much do UNADJUSTED SPIN-OFF price steps distort the champion? (own data audit). broker.py asks Alpaca for
adjustment="split", which leaves a spin-off as an overnight crash in the parent. Approximate back-adjustment: multiply all
prices before the ex-date by (1 + parent's overnight gap) / (1 + SPY's overnight gap). Rules fixed before the first run.
Backtest only."""
# parent -> first session without the spun-off business (confirmed by the price step in the cache)
EVENTS = [("PFE", "2020-11-17"), ("MRK", "2021-06-03"), ("IBM", "2021-11-04"), ("T", "2022-04-11"), ("GE", "2023-01-04"),
          ("DHR", "2023-10-02"), ("GE", "2024-04-02"), ("HON", "2025-10-30"), ("CMCSA", "2026-01-05"), ("HON", "2026-06-29")]

def factor(bars, spy, ex):
    """price factor for everything before `ex`, or None when the date is missing / there is no earlier bar."""
    i = next((k for k, b in enumerate(bars) if b["t"][:10] == ex), 0)
    j = next((k for k, b in enumerate(spy) if b["t"][:10] == ex), 0)
    if not i or not j: return None
    return (bars[i]["o"] / bars[i - 1]["c"]) / (spy[j]["o"] / spy[j - 1]["c"])

def back_adjust(bars_by, events=EVENTS):
    """copy of bars_by with the events removed (volume untouched), and the list of (symbol, ex-date, factor) applied."""
    out = dict(bars_by); applied = []
    for sym, ex in events:
        if sym not in out: continue
        f = factor(out[sym], bars_by["SPY"], ex)
        if f is None: continue
        out[sym] = [dict(b, o=b["o"] * f, h=b["h"] * f, l=b["l"] * f, c=b["c"] * f) if b["t"][:10] < ex else b for b in out[sym]]
        applied.append((sym, ex, f))
    return out, applied

def polluted(trade_sym, trade_day, days_by_sym, events=EVENTS, window=200):
    """sessions since the latest spin-off of this symbol at the signal day, if within `window` (0 = the ex-date itself)."""
    best = None
    for sym, ex in events:
        d = days_by_sym.get(sym, [])
        if sym != trade_sym or ex not in d or trade_day not in d: continue
        k = d.index(trade_day) - d.index(ex)
        if 0 <= k < window and (best is None or k < best): best = k
    return best

def inject(bars, i, step):
    """copy of bars in which the stock appears to drop `step` (0.1 = 10%) at the open of bar i: all earlier prices scaled up."""
    f = 1 / (1 - step)
    return [dict(b, o=b["o"] * f, h=b["h"] * f, l=b["l"] * f, c=b["c"] * f) for b in bars[:i]] + bars[i:]

def stress(steps=(0.0, 0.03, 0.05, 0.08, 0.12, 0.20), window=300):
    """If the ex-date had fallen on ANY stock-day of 2021-25 with the market conditions on: would the champion have bought it?"""
    import lab, sweep, challenger
    from sweep import trend_ok, sim
    from lab_breadth import breadth_series
    from lab_trigabl import fires
    from lab_zscore import zreg
    raw = lab.load_bars(); AS, ctx = sweep.load_all(); BR = breadth_series(AS)
    print("\n== synthetic spin-off stress, 2021-25 (every stock-day with SPY>200d and breadth>=10%)")
    for step in steps:
        n = 0; got = []
        for sym, A in AS.items():
            for i, d in enumerate(A["t"]):
                if not ("2021" <= d <= "2025-12-15") or i < 260: continue
                if BR.get(d, (0, 0))[0] < 0.10 or not challenger.gate2(ctx, d, "long", "spy200"): continue
                w = raw[sym][max(0, i - window):i + 12]; k = min(i, window)
                X = sweep.build(inject(w, k, step)); n += 1
                v = challenger.vol60(X, k)
                if not (fires(X, k, "live:AEF") and trend_ok(X, k, "long", "s50_200") and v is not None and v >= 1.75
                        and zreg(X, k, 20) < -1.5): continue
                r = sim(X, k, "long", 4.0, "prevhl", 7)
                if r and r["te"] <= "2025-12-31": got.append(r)
        s = lab.research.stat(got) if got else None
        print(f"  step {100 * step:4.0f}%: stock-days={n} qualify={len(got):5} ({100 * len(got) / n:.2f}%)"
              + (f" win={s['win']} pf={s['pf_pct']} avg={s['avg_pct']}%" if s else ""), flush=True)

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    PT.gate_ok = challenger.gate2
    raw_bars = lab.load_bars(); adj_bars, applied = back_adjust(raw_bars)
    print("data through", raw_bars["SPY"][-1]["t"][:10])
    for s, ex, f in applied: print(f"  {s:6} {ex}  price step removed: {100 * (f - 1):+.1f}%")
    days = {s: [b["t"][:10] for b in v] for s, v in raw_bars.items()}
    orig = lab.load_bars; res = {}
    for name, B in (("cache (split only)", raw_bars), ("spin-off adjusted", adj_bars)):
        lab.load_bars = lambda path=None, B=B: B
        AS, ctx = sweep.load_all()
        res[name] = {"live": challenger.live_like(AS, ctx), "flat": challenger.live_like(AS, ctx, tilt=False)}
    lab.load_bars = orig
    pf = lambda v: lab.research.stat(v)["pf_pct"] if v else None
    for lbl, a, b in (("2021-25", "2021", "2025"),):
        for name, R in res.items():
            for kind in ("live", "flat"):
                T = [t for t in R[kind] if a <= t["t"][:4] <= b and t["t_exit"][:4] <= b]
                P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
                ys = " / ".join(f"{pf([t for t in tt if t['t'][:4] == str(y)])}" for y in range(2021, 2026))
                print(f"{name:20} {kind:4} signals={len(T)} n={P['n']} win={P['win']} pf={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']} L12={pf([t for t in tt if t['t'][:4] == '2025'])} | {ys}")
    key = lambda T: {(t["sym"], t["t"][:10]): t for t in T}
    A, B = key(res["cache (split only)"]["flat"]), key(res["spin-off adjusted"]["flat"])
    print("\n== signals that differ (all years; 2026 results not printed)")
    for lbl, X, Y in (("only with the unadjusted cache", A, B), ("only after adjustment", B, A)):
        for k in sorted(set(X) - set(Y)):
            pnl = f"{X[k]['pnl_pct']:+.2f}%" if k[1] < "2026" else "(2026)"
            print(f"  {lbl:32} {k[0]:6} {k[1]} since-spin={polluted(k[0], k[1], days)} {pnl}")
    print("\n== champion signals on a parent within 200 sessions of its spin-off (unadjusted cache)")
    for k in sorted(A):
        n = polluted(k[0], k[1], days)
        if n is not None: print(f"  {k[0]:6} {k[1]} sessions_since={n}", f"{A[k]['pnl_pct']:+.2f}%" if k[1] < "2026" else "(2026)")
    print("\n== champion signals whose holding window crosses a spin-off ex-date (the backtest books a fake loss)")
    n = 0
    for (s, d), t in sorted(A.items()):
        for sym, ex in EVENTS:
            if s == sym and d < ex <= t["t_exit"][:10]: n += 1; print(f"  {s} {d} -> {t['t_exit'][:10]} ex {ex}")
    print("  total", n)
    stress()

if __name__ == "__main__":
    main()
