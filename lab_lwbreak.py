"""Lab run 147 (2026-12-05): intraday volatility breakout, Larry Williams style (web idea).
Sources: https://www.snappchart.app/blog/strategy-playbooks/larry-williams-trading-strategy (buy stop = open + k x prior-day range,
k 0.25-0.5, not official) and https://mistakesoninvesting.substack.com/p/intraday-volatility-breakouts-an (open +/- 0.4 x ATR5, exit
at the close; ETFs, 1-minute data 2021-26; claimed PF 1.2-1.4 for 2021-25, 0.93 in 2026, unverified).
Rules, fixed before the first run, long only, daily bars: buy stop at today's open + k x (prior range or prior 5-day ATR), filled if
the day's high reaches it; sell at today's close (or next open). Stock close > SMA200 and SPY > SMA200, both on the prior close.
No protective stop (daily bars cannot order stop vs entry). Which signals get a slot is unknowable from daily bars: random order,
median over orderings. Entries 2021-2025; 2026 sealed. Backtest only."""
import random, statistics

END = "2025-12-31"
YEARS = ("2021", "2022", "2023", "2024", "2025")

def breakout(o, h, l, c, i, k=0.5, basis="range", exit_="close", slip=0.05):
    """% result of one buy-stop trade on day i, or None when not triggered / not computable. Uses only data before i plus o[i]."""
    if i < 6 or (exit_ == "next_open" and i + 1 >= len(o)): return None
    if basis == "range": size = h[i - 1] - l[i - 1]
    else: size = sum(max(h[j] - l[j], abs(h[j] - c[j - 1]), abs(l[j] - c[j - 1])) for j in range(i - 5, i)) / 5
    level = o[i] + k * size
    if size <= 0 or h[i] < level: return None
    out = c[i] if exit_ == "close" else o[i + 1]
    return (out * (1 - slip / 100) / (level * (1 + slip / 100)) - 1) * 100

def nr7(h, l, i):
    """Was day i-1 the narrowest range of the 7 days ending i-1?"""
    if i < 7: return False
    r = [h[j] - l[j] for j in range(i - 7, i)]
    return r[-1] <= min(r)

def pf(x):
    g = sum(v for v in x if v > 0); b = -sum(v for v in x if v < 0)
    return round(g / b, 2) if b else None

def main():
    import lab, sweep, challenger
    from lab_stmom import NON_STOCKS
    AS, ctx = sweep.load_all()
    stocks = sorted(s for s in AS if s not in NON_STOCKS)
    spy = sweep.build(lab.load_bars()["SPY"])
    up = {spy["t"][i] for i in range(200, len(spy["t"])) if spy["c"][i - 1] > spy["s200"][i - 1]}   # prior close, known at the open
    start = spy["t"][200]

    def signals(syms, k=0.5, basis="range", exit_="close", slip=0.05, extra=None):
        out = []
        for s in syms:
            A = AS[s]
            for i in range(200, len(A["t"])):
                d = A["t"][i]
                if d > END or d not in up or not A["c"][i - 1] > A["s200"][i - 1]: continue
                if extra and not extra(A, i): continue
                p = breakout(A["o"], A["h"], A["l"], A["c"], i, k, basis, exit_, slip)
                if p is None: continue
                te = d if exit_ == "close" else A["t"][i + 1]
                if te <= END: out.append({"sym": s, "t": d, "t_exit": te, "pnl_pct": p, "R": p / 4, "held": 0, "side": "long", "score": 0})
        return out

    def raw(name, T):
        x = [t["pnl_pct"] for t in T]
        if len(x) < 20: print(f"  {name:34} n={len(x)} too few"); return
        byd = {}
        for t in T: byd.setdefault(t["t"], []).append(t["pnl_pct"])
        m = [statistics.fmean(v) for v in byd.values()]
        yy = " ".join(f"{y}:{pf([t['pnl_pct'] for t in T if t['t'][:4] == y])}" for y in YEARS)
        print(f"  {name:34} n={len(x):6} win={100 * sum(v > 0 for v in x) / len(x):4.1f} PF={pf(x)} avg={statistics.fmean(x):+.3f}% "
              f"day-avg={statistics.fmean(m):+.3f}% (t {statistics.fmean(m) / statistics.stdev(m) * len(m) ** .5:+.1f}) | {yy}")

    def port(name, T, n=100, kw=challenger.DEF_PORT):
        res = []
        for seed in range(n):
            rng = random.Random(seed)
            P = lab.portfolio([dict(t, score=rng.random()) for t in T], **kw); tt = P["trades"]
            row = {"n": P["n"], "win": P["win"], "pf": P["pf_pct"], "ret": P["ret_pct"], "mdd": P["mdd"]}
            row["l12"] = pf([t["pnl_pct"] for t in tt if t["t"][:4] == "2025"])
            for y in YEARS: row[y] = pf([t["pnl_pct"] for t in tt if t["t"][:4] == y])
            row["21-23"] = pf([t["pnl_pct"] for t in tt if t["t"][:4] <= "2023"]); row["24-25"] = pf([t["pnl_pct"] for t in tt if t["t"][:4] >= "2024"])
            res.append((row, tt))
        med = {k: round(statistics.median(r[0][k] for r in res if r[0][k] is not None), 2) for k in res[0][0] if any(r[0][k] is not None for r in res)}
        print(f"  {name:34}", " ".join(f"{k}={v}" for k, v in med.items()), flush=True)
        return sorted(res, key=lambda r: r[0]["ret"])[len(res) // 2][1]

    V = {"P  0.5 x range, exit close": dict(syms=stocks),
         "V1 0.4 x ATR5, exit close": dict(syms=stocks, k=0.4, basis="atr5"),
         "V2 0.5 x range, exit next open": dict(syms=stocks, exit_="next_open"),
         "V3 P after an NR7 day": dict(syms=stocks, extra=lambda A, i: nr7(A["h"], A["l"], i)),
         "V5 P, vol60>=1.75% stocks": dict(syms=stocks, extra=lambda A, i: (challenger.vol60(A, i - 1) or 0) >= 1.75)}
    print("stocks", len(stocks), "first day", start, "SPY-up days <=2025", sum(d <= END for d in up))
    print("\n-- A. all signals, flat size, 0.05% slippage each side")
    S = {n: signals(**a) for n, a in V.items()}
    for n, T in S.items(): raw(n, T)

    # control: buy at the open, sell at the close, no trigger
    ctl = []
    for s in stocks:
        A = AS[s]
        for i in range(200, len(A["t"])):
            if A["t"][i] <= END and A["t"][i] in up and A["c"][i - 1] > A["s200"][i - 1]:
                ctl.append({"t": A["t"][i], "pnl_pct": (A["c"][i] * .9995 / (A["o"][i] * 1.0005) - 1) * 100})
    raw("C  open->close, no trigger", ctl)

    print("\n-- B. slippage per side (P and V1)")
    for sl in (0.0, 0.02, 0.10, 0.20):
        raw(f"P  slip {sl}%", signals(stocks, slip=sl)); raw(f"V1 slip {sl}%", signals(stocks, k=0.4, basis="atr5", slip=sl))

    print("\n-- C. portfolio 10% x 12, 4/day, sector cap 2 (median of 100 random fill orders)")
    mids = {n: port(n, T) for n, T in S.items()}

    print("\n-- D. champion and champion + sleeve (separate capital, daily realized returns, 10% positions)")
    ch = [t for t in challenger.live_like(AS, ctx) if t["t_exit"][:10] <= END]
    CH = lab.portfolio(ch, **challenger.DEF_PORT)
    port("champion (live tilt)", ch, n=1)
    days = [d for d in spy["t"] if min(t["t"][:10] for t in ch) <= d <= END]
    def daily(T):
        r = {d: 0.0 for d in days}
        for t in T:
            d = t["t_exit"][:10]
            if d in r: r[d] += 0.10 * t["pnl_pct"] / 100
        return [r[d] for d in days]
    def stats(name, x):
        eq = peak = 1.0; dd = 0.0; yr = {}
        for d, v in zip(days, x):
            eq *= 1 + v; peak = max(peak, eq); dd = max(dd, 1 - eq / peak); yr[d[:4]] = yr.get(d[:4], 1) * (1 + v)
        print(f"  {name:30} ret={100 * (eq - 1):6.1f} DD={100 * dd:5.1f} sharpe={statistics.fmean(x) / statistics.pstdev(x) * 252 ** .5:.2f} | "
              + " ".join(f"{y}:{100 * (v - 1):+.1f}" for y, v in sorted(yr.items())))
    c = daily(CH["trades"]); stats("champion", c)
    for n, T in mids.items():
        if not n.startswith(("P ", "V1", "V2")): continue
        x = daily(T); stats(n[:2] + " alone", x); stats("champion + " + n[:2], [a + b for a, b in zip(c, x)])
        print(f"     daily corr champion~{n[:2]} {statistics.correlation(c, x):.2f}; joint PF {pf([t['pnl_pct'] for t in CH['trades'] + T])}")

if __name__ == "__main__":
    main()
