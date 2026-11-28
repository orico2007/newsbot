"""Lab run 91b (2026-11-28): live-vs-backtest gap. mr signals carry a 4 x ATR stop and bot._enter_signal passes it to
risk.evaluate_entry as `override`; evaluate_entry REJECTS any override farther than swing.long.max_stop_pct (12%), so live
skips every mr signal with ATR14 > 3% of price. sweep.sim (all backtests) has no such cap. This measures the effect and the
options. Backtest only; no live file is changed."""
import datetime
import lab, market, sweep, challenger
from risk import evaluate_entry
from rules_loader import load_rules
from sweep import sim
from lab_52wh import row
from lab_smallacct import live_trades, load, simulate, stats, show

def live_accepts(rules, price, atr, stop_atr=4.0):
    """Ask the real live risk gate whether it would accept an mr long with this price and ATR (big account, no positions)."""
    d = evaluate_entry(rules, "swing", "long", "ZZZ", price, price, 1e9, {"equity": 1e6, "last_equity": 1e6, "buying_power": 1e6},
                       [], {}, True, atr=atr, override=(price - stop_atr * atr, price + 8 * atr), size_mult=2.5)
    return d.ok

def clamp(AS, IX, t, cap):
    """Re-simulate a trade with the stop distance clamped to cap x price (hold 7, prior-high exit, as live)."""
    A = AS[t["sym"]]; i = IX[t["sym"]][t["t"]]
    k = min(4.0, cap * A["c"][i] / A["atr"][i])
    r = sim(A, i, "long", k, "prevhl", 7)
    return dict(t, pnl_pct=r["pnl_pct"], R=r["R"], t_exit=r["te"], te=r["te"], held=r["held"])

def vetoes(T, bars):
    """Which signals the live market gate (bot._gate -> market.alignment + market.kill) would block, reconstructed on daily closes.
    Approximation: live evaluates about 15 minutes before the close; regime/sector ranks may come from a cache up to 1h old."""
    spy = bars["SPY"]; reg = lab.spy_regime_series(spy)
    etf = {e: bars[e] for e in market.SECTORS if e in bars}
    chg = lambda S: {S[i]["t"][:10]: (S[i]["c"] / S[i - 1]["c"] - 1) * 100 for i in range(1, len(S))}
    sc, vc = chg(spy), chg(bars["VIXY"]) if "VIXY" in bars else {}
    cache = {}
    def ranked(d):
        if d not in cache:
            sl = [x for x in spy if x["t"][:10] <= d][-300:]
            cache[d] = [r["etf"] for r in market.rank_sectors({e: [x for x in b if x["t"][:10] <= d][-300:] for e, b in etf.items()}, sl)]
        return cache[d]
    out = {}
    for t in T:
        d = t["t"][:10]; o = ranked(d); sec = market.SECTOR_OF.get(t["sym"]); why = []
        if sec in set(o[-3:]): why.append("lagging sector")
        if reg.get(d) == "bear" and sec not in set(o[:3]): why.append("bear regime")
        s, v = sc.get(d, 0), vc.get(d, 0)
        if abs(s) >= 5 or s <= -2 or v >= 10: why.append("kill switch")
        out[(t["sym"], t["t"])] = why
    return out

if __name__ == "__main__":
    AS, ctx, bars, closes = load(); T = live_trades(AS, ctx); rules = load_rules()
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    atrp = lambda t: AS[t["sym"]]["atr"][IX[t["sym"]][t["t"]]] / t["px"]
    acc = [t for t in T if live_accepts(rules, t["px"], atrp(t) * t["px"])]
    rej = [t for t in T if not live_accepts(rules, t["px"], atrp(t) * t["px"])]
    print(f"signals {len(T)}: live gate accepts {len(acc)}, rejects {len(rej)}")
    for y in "2021 2022 2023 2024 2025 2026".split():
        print(f"  {y}: rejected {sum(t['t'][:4] == y for t in rej)}/{sum(t['t'][:4] == y for t in T)}")
    cal = [d for d in AS["AAPL"]["t"] if d >= min(t["t"] for t in T)]
    cut = (datetime.date.fromisoformat(cal[-1][:10]) - datetime.timedelta(days=365)).isoformat()
    V = [("documented backtest (no cap)", T), ("LIVE ACTUAL (reject ATR>3%)", acc), ("only the rejected ones", rej),
         ("clamp stop to 12%, keep all", [clamp(AS, IX, t, .1199) for t in T]),
         ("reject only if stop >16%", [t for t in T if 4 * atrp(t) <= .16]),
         ("reject only if stop >20%", [t for t in T if 4 * atrp(t) <= .20])]
    print("\n== standard 10% x 12, 4/day (lab.portfolio, flat size)")
    for nm, S in V: row(nm, S, challenger.DEF_PORT, cut)
    print("\n== standard, with the live clipped 3-flag size tilt (PF size-weighted)")
    rk, ib, vr = challenger.disp_rank(), challenger.spy_ibs(), challenger.spy_volratio()
    def mult(t):
        d = t["t"][:10]; m = 1.0
        for on in ((rk.get(d) or 0) >= .5, ib.get(d, 1) < .3, vr.get(d, 0) >= 1.1): m *= 1.25 if on else .75
        return min(1.5, max(.5, m))
    for nm, S in V:
        row(nm, [dict(t, pnl_pct=t["pnl_pct"] * mult(t)) for t in S], challenger.DEF_PORT, cut)
    print("\n== dollar simulator, daily mark-to-market DD: $100k 10%x12 and small $1500 25%x4")
    for nm, S in V:
        show("std " + nm, stats(simulate(S, closes, cal, cash0=1e5, size_pct=10, max_pos=12, per_day=4), cut))
        show("small " + nm, stats(simulate(S, closes, cal), cut))
    print("options tried: 3 (clamp 12, cap 16, cap 20) on top of the 2 existing behaviours")

    print("\n== second live-vs-backtest gap: the market/sector veto and kill switch also apply to mr entries")
    W = vetoes(T, bars); has = lambda t, k: k in W[(t["sym"], t["t"])]
    for k in ("lagging sector", "bear regime", "kill switch"):
        sub = [t for t in T if has(t, k)]; print(f"signals vetoed by {k}: {len(sub)}")
        if sub: row(f"only signals vetoed: {k}", sub, challenger.DEF_PORT, cut)
    G = [("no cap, WITH market gate", [t for t in T if not W[(t["sym"], t["t"])]]),
         ("LIVE: cap 12% AND market gate", [t for t in acc if not W[(t["sym"], t["t"])]]),
         ("cap 12%, skip lagging-sector veto only", [t for t in acc if not (has(t, "bear regime") or has(t, "kill switch"))])]
    G += [(f"no cap, only the {k} veto", [t for t in T if not has(t, k)]) for k in ("lagging sector", "bear regime", "kill switch")]
    for nm, S in G:
        row(nm, S, challenger.DEF_PORT, cut)
        show("small " + nm, stats(simulate(S, closes, cal), cut))
    print("gate variants tried:", len(G))
