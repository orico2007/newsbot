"""Lab run 123 (2026-12-02): turn-of-the-year / tax-loss-selling rebound - buy this year's biggest losers late in December, sell in
January (web idea). Backtest only. Selection turns 2021/22-2022/23, confirmation 2023/24-2024/25; the Dec-2025 turn stays sealed
unless run with `sealed`. Usage: python3 lab_toy.py [sealed]"""
import random, statistics, sys
import lab, sweep, challenger
from sweep import sim
from lab_52wh import row

N = 12
SELECT, CONFIRM, SEALED = ("2021", "2022"), ("2023", "2024"), "2025"   # year of the December entry
MIN_UNIVERSE = 50   # most cached symbols start 2020-07, so Dec 2020 has only a handful with a full YTD
NOSTOP = 100.0   # ATR multiple so far away that the stop never triggers

def month_dates(cal):
    """'YYYY-MM' -> that month's session dates in order."""
    out = {}
    for d in cal: out.setdefault(d[:7], []).append(d)
    return out

def next_month(ym):
    y, m = int(ym[:4]), int(ym[5:])
    return f"{y + m // 12}-{m % 12 + 1:02d}"

def window(M, ym, back, fwd):
    """(entry date = back-th last session of month ym, exit date = fwd-th session of the next month), or None."""
    nx = next_month(ym)
    if len(M.get(ym, [])) < back or len(M.get(nx, [])) < fwd: return None
    return M[ym][-back], M[nx][fwd - 1]

def formation(A, i, mode):
    """Return (%) used to rank at index i, known at that close: 'ytd' = since the previous year's last close; int = trailing sessions."""
    if mode == "ytd":
        y = A["t"][i][:4]; j = i
        while j >= 0 and A["t"][j][:4] == y: j -= 1
        if j < 0: return None
    else:
        j = i - mode
        if j < 0: return None
    return (A["c"][i] / A["c"][j] - 1) * 100

def universe(AS, IX, d0, d1, mode, stop=NOSTOP):
    """Every stock that can be held from the close of d0 to the close of d1: list of trade dicts with formation return f."""
    out = []
    for sym, A in AS.items():
        i, j = IX[sym].get(d0), IX[sym].get(d1)
        if i is None or j is None or j <= i: continue
        f = formation(A, i, mode)
        if f is None: continue
        r = sim(A, i, "long", stop, "none", j - i)
        if r: r.update(sym=sym, t_exit=r["te"], side="long", rule="toy", f=f, score=-f); out.append(r)
    return out

def losers(U, n=N, below=0.0):
    return sorted((t for t in U if t["f"] < below), key=lambda t: t["f"])[:n]

def mean(T): return statistics.mean(t["pnl_pct"] for t in T)

def turns(AS, IX, M, years, back, fwd, n=N, below=0.0, stop=NOSTOP, spy=None, min_u=MIN_UNIVERSE):
    out = {}
    for y in years:
        w = window(M, y + "-12", back, fwd)
        if not w: continue
        U = universe(AS, IX, *w, "ytd", stop); B = losers(U, n, below)
        if B and len(U) >= min_u: out[y] = dict(B=B, U=U, basket=mean(B), uni=mean(U), spy=(spy[w[1]] / spy[w[0]] - 1) * 100 if spy else None)
    return out

def line(name, R):
    def agg(ys):
        ex = [R[y]["basket"] - R[y]["uni"] for y in ys if y in R]
        return f"{statistics.mean(ex):+6.2f} ({sum(e > 0 for e in ex)}/{len(ex)})" if ex else "  n/a"
    T = [t for y in R for t in R[y]["B"]]
    gp = sum(t["pnl_pct"] for t in T if t["pnl_pct"] > 0); gl = -sum(t["pnl_pct"] for t in T if t["pnl_pct"] < 0)
    yrs = " ".join(f"{y}:{R[y]['basket']:+.1f}/{R[y]['basket'] - R[y]['uni']:+.1f}(n{len(R[y]['B'])})" for y in R)
    print(f"{name:34} n={len(T):3} win={100 * sum(t['pnl_pct'] > 0 for t in T) / len(T):4.1f} PF={gp / gl if gl else float('inf'):5.2f} "
          f"avg={mean(T):+5.2f} excess sel {agg(SELECT)} conf {agg(CONFIRM)} | {yrs}")

def random_pctile(R, years, draws=2000, seed=1):
    """Share of random same-size baskets (same windows) whose mean excess is below the loser basket's."""
    rng = random.Random(seed); ys = [y for y in years if y in R]
    real = statistics.mean(R[y]["basket"] - R[y]["uni"] for y in ys)
    sims = [statistics.mean(mean(rng.sample(R[y]["U"], len(R[y]["B"]))) - R[y]["uni"] for y in ys) for _ in range(draws)]
    return 100 * sum(s < real for s in sims) / draws

if __name__ == "__main__":
    sealed = "sealed" in sys.argv
    AS, _ = sweep.load_all(); spyb = lab.load_bars()["SPY"]
    spy = {b["t"][:10]: b["c"] for b in spyb}; M = month_dates(sorted(spy))
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    years = SELECT + CONFIRM + ((SEALED,) if sealed else ())
    P = turns(AS, IX, M, years, 10, 10, spy=spy)
    print("basket % / excess vs equal-weight universe, by year of the December entry")
    line("PRIMARY 10th-last Dec -> 10th Jan", P)
    for y in P: print(f"   {y}: SPY {P[y]['spy']:+.2f}  universe {P[y]['uni']:+.2f}  basket {P[y]['basket']:+.2f}  names {[t['sym'] for t in P[y]['B']]}")
    for nm, ys in (("select", SELECT), ("confirm", CONFIRM), ("all", SELECT + CONFIRM)):
        print(f"   random-basket percentile {nm}: {random_pctile(P, ys):.1f}")
    print("--- variants")
    for back in (10, 5, 1):
        for fwd in (5, 10, 20):
            if (back, fwd) != (10, 10): line(f"entry {back}th-last Dec, exit {fwd}th Jan", turns(AS, IX, M, years, back, fwd))
    line("only names down 10%+ YTD", turns(AS, IX, M, years, 10, 10, below=-10.0))
    line("primary with 4 ATR stop", turns(AS, IX, M, years, 10, 10, stop=4.0))
    line("bottom 4", turns(AS, IX, M, years, 10, 10, n=4))
    print("--- placebo months: bottom 12 by trailing 235-session return, 10th-last day of month -> 10th of next")
    by_month = {}
    for ym in sorted(M):
        y, m = ym[:4], ym[5:]
        if y > SEALED or (y == SEALED and m == "12" and not sealed): continue
        w = window(M, ym, 10, 10)
        if not w: continue
        U = universe(AS, IX, *w, 235); B = losers(U)
        if len(U) >= MIN_UNIVERSE and B: by_month.setdefault(m, []).append(mean(B) - mean(U))
    for m, ex in sorted(by_month.items()):
        print(f"   {m}: n={len(ex)} excess {statistics.mean(ex):+.2f} median {statistics.median(ex):+.2f} positive {sum(e > 0 for e in ex)}/{len(ex)}")
    print("--- portfolio (10% x 12, 4/day), trades entered before", "2027" if sealed else "2025-12-01")
    end = "9999" if sealed else "2025-12-01"
    champ = [t for t in challenger.live_like(AS, _) if t["t"] < end]
    sleeve = [dict(t, score=-1000 - t["f"]) for y in P for t in P[y]["B"]]
    cut = "2024-12-01"
    row("champion", champ, challenger.DEF_PORT, cut)
    row("sleeve alone (max 4 enter per day)", sleeve, challenger.DEF_PORT, cut)
    row("champion + sleeve", champ + sleeve, challenger.DEF_PORT, cut)
    row("sleeve alone, all 12 enter", sleeve, dict(size_pct=10, max_pos=12, per_day=12, sector_cap=0), cut)
