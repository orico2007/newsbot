"""Lab run 97 part B (2026-11-29): the reference backtest applies a 3-bar per-rule cooldown BEFORE the breadth / vol60 / regression-z
filters, so a non-qualifying RSI(2) signal can suppress a later qualifying one. The live bot has no such rule. Backtest only."""
import datetime
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_smallacct import live_trades, simulate, stats
from lab_trigabl import trades

def suppressed(faithful, reference):
    """candidates the live bot could take that the reference backtest never sees."""
    seen = {(t["sym"], t["t"]) for t in reference}
    return [t for t in faithful if (t["sym"], t["t"]) not in seen]

def tilted(T):
    """live clipped three-flag size tilt (PF becomes size-weighted)."""
    rank, ibs, vr = challenger.disp_rank(), challenger.spy_ibs(), challenger.spy_volratio(); out = []
    for t in T:
        d = t["t"][:10]; m = 1.0
        for on in ((rank.get(d) or -1) >= .5, ibs.get(d, 1) < .3, vr.get(d, 0) >= 1.1): m *= 1.25 if on else .75
        out.append(dict(t, pnl_pct=t["pnl_pct"] * max(.5, min(1.5, m))))
    return out

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS); ref = live_trades(AS, ctx)
    def show(name, T):
        row(name, T, challenger.DEF_PORT, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            row("   " + lbl, [x for x in T if a <= x["t"][:4] <= b], challenger.DEF_PORT, cut)
    C = {n: trades(AS, ctx, B, F, "live:AEF", cooldown=n) for n in (0, 1, 2, 3, 5, 10)}
    show("reference (cooldown before filters)", ref)
    for n, T in C.items(): show(f"filters first, cooldown {n}", T)
    show("reference + tilt", tilted(ref)); show("filters first cd0 + tilt", tilted(C[0]))
    X = suppressed(C[0], ref)
    print("suppressed candidates", sweep.stats(X), {y: sweep.stats(v) for y, v in sorted(sweep.per_year(X).items())})
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    cal = [d for d in AS["AAPL"]["t"] if d >= min(t["t"] for t in ref)]
    for nm, T in (("reference", ref), ("filters first cd0", C[0])):
        T = [dict(t, px=AS[t["sym"]]["c"][IX[t["sym"]][t["t"]]]) for t in T]
        s = stats(simulate(T, closes, cal, cash0=1e5, size_pct=10, max_pos=12, per_day=4), cut)
        print("$100k daily mark-to-market", nm, {k: s[k] for k in ("n", "win", "pf", "ret", "mdd", "l12", "worst", "years")})
