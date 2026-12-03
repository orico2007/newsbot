"""Lab run 127 (2026-12-03): short-term mean reversion on NON-EQUITY ETFs (gold, Treasuries, credit, dollar) as an
uncorrelated sleeve next to the champion. Own idea. Backtest only. 2026 entries are dropped (sealed).
Needs bars_cache/bars.json.gz and bars_cache/cross.json.gz (price-only bars: dividends/coupons are not included)."""
import random, statistics
import lab, sweep, challenger, research
import portfolio_test as PT

UNI = ["GLD", "TLT", "IEF", "LQD", "HYG", "UUP"]   # SHY left out: its moves are smaller than the costs
HOLD, STOP = 7, 4.0

def trigger(A, i, kind):
    r2, ibs = A["r2"][i], A["ibs"][i]
    if r2 is None: return False
    if kind == "r2_10": return r2 < 10
    if kind == "r2_5": return r2 < 5
    if kind == "r2_5&ibs": return r2 < 5 and ibs < .25
    if kind == "ibs": return ibs < .25
    if kind == "r2_10&ext": return r2 < 10 and A["s10"][i] - A["c"][i] > 1.5 * A["atr"][i]
    raise ValueError(kind)

def uptrend(A, i, trend):
    if trend == "none": return A["s200"][i] is not None   # same start date as the filtered rows
    if A["s200"][i] is None: return False
    if trend == "s200": return A["c"][i] > A["s200"][i]
    return A["c"][i] > A["s50"][i] > A["s200"][i]

def trades(AS, kind="r2_10", trend="s200", exit_="prevhl", slip=sweep.SLIP, end="2026"):
    """one position per ETF at a time: no new entry before the previous trade of the same ETF has closed."""
    out = []; old = sweep.SLIP; sweep.SLIP = slip
    try:
        for sym, A in AS.items():
            free = ""
            for i in range(199, len(A["c"]) - 1):
                d = A["t"][i]
                if d >= end or d < free or not uptrend(A, i, trend) or not trigger(A, i, kind): continue
                r = sweep.sim(A, i, "long", STOP, exit_, HOLD)
                if r:
                    out.append(dict(r, sym=sym, t_exit=r["te"], side="long", score=-A["r2"][i])); free = r["te"]
    finally: sweep.SLIP = old
    return out

def eligible(A, trend="s200", end="2026"):
    """P&L of the same exit entered on EVERY eligible day (the unconditional baseline for one ETF)."""
    out = []
    for i in range(199, len(A["c"]) - 1):
        if A["t"][i] < end and uptrend(A, i, trend):
            r = sweep.sim(A, i, "long", STOP, "prevhl", HOLD)
            if r: out.append(r["pnl_pct"])
    return out

def combine(champ, sleeve):
    """champion keeps priority for the shared slots."""
    return [dict(t, score=t["score"] + 1000) for t in champ] + sleeve

def monthly(T):
    m = {}
    for t in T: m[t["t_exit"][:7]] = m.get(t["t_exit"][:7], 0) + t["pnl_pct"] * 0.10
    return m

def show(name, T):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    st = lambda a, b: research.stat([t for t in tt if a <= t["t"][:4] <= b])["pf_pct"] if any(a <= t["t"][:4] <= b for t in tt) else None
    ys = {y: st(y, y) for y in sorted({t["t"][:4] for t in tt})}
    print(f"{name:40} n={P['n']:4} win={P['win']:5} PF={P['pf_pct']:5} avg={P['avg_pct']:6} ret={P['ret_pct']:5} mdd={P['mdd']:4} | "
          f"21-23 {st('2021','2023')} 24-25 {st('2024','2025')} | L12(2025) {st('2025','2025')} | {ys}")
    return P

if __name__ == "__main__":
    cross = lab.load_bars("bars_cache/cross.json.gz")
    X = {s: sweep.build(cross[s]) for s in UNI}
    print("cross data", {s: (A["t"][0], A["t"][-1]) for s, A in X.items()})
    V = [("PRIMARY RSI2<10, >SMA200", {}), ("RSI2<5", dict(kind="r2_5")), ("RSI2<5 & IBS<.25", dict(kind="r2_5&ibs")),
         ("IBS<.25", dict(kind="ibs")), ("RSI2<10 & 1.5 ATR under SMA10", dict(kind="r2_10&ext")),
         ("RSI2<10, no trend filter", dict(trend="none")), ("RSI2<10, close>SMA50>SMA200", dict(trend="s50_200")),
         ("RSI2<10, exit close>SMA5", dict(exit_="ma5"))]
    print("variants:", len(V))
    for slip in (sweep.SLIP, 0.0):
        print(f"\n== sleeve alone, slippage {slip}%/side")
        for nm, kw in V: show(nm, trades(X, slip=slip, **kw))
    prim = trades(X)
    print("\n== primary by ETF (avg %: trade vs the same exit on every uptrend day)")
    base = {s: eligible(X[s]) for s in UNI}
    for s in UNI:
        T = [t for t in prim if t["sym"] == s]
        if T: print(f"  {s}: n={len(T)} {research.stat(T)['pf_pct']=} avg={statistics.mean(t['pnl_pct'] for t in T):.3f} base={statistics.mean(base[s]):.3f} (days {len(base[s])})")
    rng = random.Random(7)
    for lbl, a, b in (("all", "0", "9"), ("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
        T = [t for t in prim if a <= t["t"][:4] <= b]
        pools = {s: [r for r in (sweep.sim(X[s], i, "long", STOP, "prevhl", HOLD) for i in range(199, len(X[s]["c"]) - 1)
                                 if a <= X[s]["t"][i][:4] <= b and X[s]["t"][i] < "2026" and uptrend(X[s], i, "s200")) if r] for s in UNI}
        real = statistics.mean(t["pnl_pct"] for t in T)
        null = [statistics.mean(rng.choice(pools[t["sym"]])["pnl_pct"] for t in T) for _ in range(2000)]
        print(f"  placebo {lbl}: n={len(T)} avg {real:.3f} vs random uptrend days median {statistics.median(null):.3f}; beats {100*sum(x < real for x in null)/len(null):.0f}%")

    print("\n== with the champion (live-like, tilted; PF size-weighted)")
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] < "2026"]
    C = show("champion", champ)
    for nm, kw in V[:3]:
        S = trades(X, **kw)
        P = show("champion + " + nm, combine(champ, S))
        a, b = monthly(C["trades"]), monthly(lab.portfolio(S, **challenger.DEF_PORT)["trades"])
        ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13) if f"{y}-{m:02}" >= "2021-06"]
        print(f"      monthly P&L correlation with champion {statistics.correlation([a.get(m, 0) for m in ms], [b.get(m, 0) for m in ms]):.2f}")
