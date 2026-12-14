"""Lab run 221: multi-asset daily pullback, 1-day hold, as a second sleeve (web idea: Quantpedia,
https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/).
Rule: close > SMA200 and N down closes in a row (or RSI2 < 20) -> buy at that close, sell at the next close;
all active assets share the sleeve equally. Rules fixed before the first run. 2026 is sealed (data cut).
The source uses SPY EEM IEF FXE GLD DBC; the cache has no EEM, FXE, DBC, so IWM, UUP, XLE stand in.
Price-only bars (no dividends). Backtest only. Needs bars.json.gz and cross.json.gz in bars_cache/."""
import random, statistics
import lab, sweep
import lab_gtaa as G

ASSETS = ["SPY", "IWM", "IEF", "UUP", "GLD", "XLE"]
END, START, SLIP = "2026", "2021-05-20", 0.05      # START: first day with a 200d average on the cross bars


def load(assets=ASSETS):
    b, x = lab.load_bars(), lab.load_bars("bars_cache/cross.json.gz")
    out = {}
    for s in assets:
        rows = [r for r in (x.get(s) or b[s]) if r["t"][:10] < END]
        out[s] = ([r["t"][:10] for r in rows], [r["c"] for r in rows])
    return out


def flags(c, kind, trend=True):
    """flag[i]: signal at the close of day i, using closes up to i only."""
    r2 = sweep.rsi_wilder(c, 2) if kind == "rsi" else None
    out = [False] * len(c)
    for i in range(200, len(c)):
        if trend and not c[i] > sum(c[i - 199:i + 1]) / 200: continue
        if kind == "rsi": out[i] = r2[i] is not None and r2[i] < 20
        elif kind == "any": out[i] = True
        else: out[i] = all(c[i - k] < c[i - k - 1] for k in range(int(kind)))
    return out


def signals(P, kind, trend=True):
    return {s: {d[i] for i, f in enumerate(flags(c, kind, trend)) if f and d[i] >= START} for s, (d, c) in P.items()}


def trades(P, sig, hold=1, slip=SLIP):
    """one trade per signal close, exit `hold` closes later; no overlap on the same asset."""
    out = []
    for s, (d, c) in P.items():
        free = 0
        for i in range(len(c) - hold):
            if i < free or d[i] not in sig[s]: continue
            e, x = c[i] * (1 + slip / 100), c[i + hold] * (1 - slip / 100)
            out.append({"sym": s, "t": d[i], "te": d[i + hold], "pnl_pct": (x / e - 1) * 100})
            free = i + hold
    return out


def daily(P, sig, days, slip=SLIP):
    """sleeve daily returns (1-day hold, equal weight over the day's signals, unused = cash at 0)."""
    px = {s: dict(zip(d, c)) for s, (d, c) in P.items()}
    w, out = {}, {}
    for k, day in enumerate(days):
        r = 0.0
        if k:
            moves = {s: px[s].get(day, px[s].get(days[k - 1])) / px[s][days[k - 1]] - 1 for s in w}
            r = sum(w[s] * moves[s] for s in w)
            w = {s: w[s] * (1 + moves[s]) / (1 + r) for s in w}
        on = [s for s in P if day in sig[s]]
        new = {s: 1 / len(on) for s in on}
        r -= sum(abs(new.get(s, 0) - w.get(s, 0)) for s in set(new) | set(w)) * slip / 100
        w = new
        out[day] = r
    return out


def line(name, T):
    last = [t for t in T if t["t"] >= "2025"]
    ys = "/".join(f"{sweep.pf([t for t in T if t['t'][:4] == y]):.2f}" for y in ("2021", "2022", "2023", "2024", "2025"))
    print(f"  {name:34} n={len(T):4} win={100 * sum(t['pnl_pct'] > 0 for t in T) / len(T):4.1f} PF={sweep.pf(T):.2f} "
          f"avg={statistics.mean(t['pnl_pct'] for t in T):+.3f}% 2025 n={len(last)} PF={sweep.pf(last):.2f} | PF 21-25 {ys}")


def placebo(P, sig, days, draws=1000, seed=7):
    """same number of signal days per asset and year, drawn from that asset's days above its SMA200."""
    pool = signals(P, "any")
    rng = random.Random(seed); null_tr, null_ret = [], []
    for _ in range(draws):
        s2 = {}
        for s in P:
            s2[s] = set()
            for y in ("2021", "2022", "2023", "2024", "2025"):
                k = sum(d[:4] == y for d in sig[s])
                s2[s] |= set(rng.sample(sorted(d for d in pool[s] if d[:4] == y), k))
        T = [t["pnl_pct"] for t in trades(P, s2)]
        null_tr.append(statistics.mean(T)); null_ret.append(G.stats(daily(P, s2, days))["ret"])
    real_tr = statistics.mean(t["pnl_pct"] for t in trades(P, sig))
    real_ret = G.stats(daily(P, sig, days))["ret"]
    print(f"  placebo: avg trade {real_tr:+.3f}% beats {100 * sum(v < real_tr for v in null_tr) / draws:.0f}% "
          f"(median {statistics.median(null_tr):+.3f}); sleeve return {real_ret:.1f} beats "
          f"{100 * sum(v < real_ret for v in null_ret) / draws:.0f}% (median {statistics.median(null_ret):.1f})")


VARIANTS = [("P1 3 down days (source pick)", "3"), ("V2 2 down days", "2"), ("V3 RSI2<20", "rsi")]

if __name__ == "__main__":
    P = load()
    days = [d for d in P["SPY"][0] if d >= START]
    print("data", days[0], days[-1], "| assets", ASSETS)
    R, S = {}, {}
    print("\n== trades, 0.05% slip per side")
    for nm, kind in VARIANTS:
        S[nm] = signals(P, kind); line(nm, trades(P, S[nm]))
    print("\n== costs and controls")
    for nm, kind in VARIANTS:
        for sl in (0.0, 0.01, 0.10): line(f"{nm[:2]} slip {sl}", trades(P, S[nm], slip=sl))
    for nm, kind in VARIANTS:
        line(f"{nm[:2]} no SMA200 filter", trades(P, signals(P, kind, trend=False)))
        for hold in (3, 5): line(f"{nm[:2]} hold {hold}", trades(P, S[nm], hold=hold))
    line("every day above SMA200 (drift)", trades(P, signals(P, "any")))
    for nm, _ in VARIANTS:
        print(nm); placebo(P, S[nm], days)
    print("\n== per asset (P1 / V2 / V3): n, avg %")
    for s in ASSETS:
        cells = []
        for nm, _ in VARIANTS:
            T = [t["pnl_pct"] for t in trades(P, S[nm]) if t["sym"] == s]
            cells.append(f"{len(T):4} {statistics.mean(T):+.3f}")
        print(f"  {s:4}", " | ".join(cells))

    print("\n== sleeves alone, daily (cash 0%)")
    for nm, _ in VARIANTS:
        R[nm] = daily(P, S[nm], days); G.show(nm, R[nm])
        G.show(f"  {nm[:2]} slip 0.01", daily(P, S[nm], days, slip=0.01))

    print("\n== with the champion (marked to market daily; sleeve only uses the champion's idle cash)")
    full = G.load()[0]
    cr, inv, taken = G.champion_daily(full)
    cr = {d: cr[d] for d in days}
    print("champion trades", len(taken))
    G.show("champion alone", cr)
    mon = lambda r: [sum(v for d, v in r.items() if d[:7] == m) for m in sorted({d[:7] for d in r})]
    for nm, _ in VARIANTS:
        for slip in (0.05, 0.01):
            sl = daily(P, S[nm], days, slip=slip)
            for share in (0.25, 0.5, 1.0):
                G.show(f"+ {share:.0%} {nm[:2]} slip {slip}", G.combine(cr, inv, sl, share))
        print(f"{'':34} monthly corr with champion {statistics.correlation(mon(cr), mon(R[nm])):.2f}")
