"""Lab run 103 (2026-11-30): PARAMETER ENSEMBLE instead of one hard cutoff per live filter. 27 neighbouring configs
(vol60 x zreg x breadth); a signal's "vote share" is the share of configs that accept it. Take / size trades by vote share.
Also shows the spread over all 27 hard configs (is the live one a lucky pick?). Chosen on 2021-23, checked on 2024-25,
2026 opened only at the end. Own idea. Backtest only."""
import datetime, itertools, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
import lab_filteraudit as FA
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats

VOL = (1.5, 1.75, 2.0)
ZS = (-1.25, -1.5, -1.75)
BR = (0.07, 0.10, 0.13)
N = len(VOL) * len(ZS) * len(BR)

def votes(vol, z, breadth):
    """number of the 27 configs that accept a signal with these facts (the axes are independent, so counts multiply)."""
    if vol is None or z is None: return 0
    return sum(vol >= t for t in VOL) * sum(z < t for t in ZS) * sum(breadth >= t for t in BR)

def pool(AS, raw, cache=None):
    """every signal at least one config accepts (trend and SPY gate as live), with its vote share attached."""
    cache = {} if cache is None else cache
    tagged = {(s["sym"], s["d"]): votes(s["vol"], s["z"], s["breadth"]) / N for s in raw}
    loose = FA.build(AS, raw, cache, vol=min(VOL), z=max(ZS), breadth=min(BR))
    return [dict(t, share=tagged[(t["sym"], t["t"])]) for t in loose]

def select(P, min_votes=1):
    return [t for t in P if t["share"] * N >= min_votes - 1e-9]

def vote_sized(T, norm):
    """size multiplier share / norm (PF becomes size-weighted); norm keeps the average bet comparable with flat sizing."""
    return [dict(t, pnl_pct=t["pnl_pct"] * t["share"] / norm) for t in T]

def norm_of(T):
    """mean vote share of the 2021-23 signals only, so later years never set the size scale."""
    return statistics.mean(t["share"] for t in FA.span(T, "2021", "2023"))

def rank_corr(a, b):
    """Spearman rank correlation, ties get their average rank (CI runs Python 3.11, which has no method="ranked")."""
    def ranks(v):
        o = sorted(v)
        return [o.index(x) + (o.count(x) - 1) / 2 for x in v]
    return statistics.correlation(ranks(a), ranks(b))

def shuffled_shares(Q, norm, draws=1000, seed=1):
    """percentile of the real vote sizing against the same trades with vote shares shuffled among them (PF, return)."""
    rng = random.Random(seed); real = FA.port(vote_sized(Q, norm)); sh = [t["share"] for t in Q]; null = []
    for _ in range(draws):
        rng.shuffle(sh); null.append(FA.port(vote_sized([dict(t, share=x) for t, x in zip(Q, sh)], norm)))
    return {k: FA.percentile(real[k], [p[k] for p in null]) for k in ("pf_pct", "ret_pct")}

def main():
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    raw = FA.raw_signals(AS, ctx, B, F); cache = {}
    print("data through", last)
    sealed = lambda T: FA.span(T, "2021", "2025")
    def windows(name, T):
        row(name, sealed(T), challenger.DEF_PORT, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            row("   " + lbl, FA.span(T, a, b), challenger.DEF_PORT, cut)

    print("\n-- A. all 27 hard configs (2021-25)")
    grid = {}
    for v, z, b in itertools.product(VOL, ZS, BR):
        T = FA.build(AS, raw, cache, vol=v, z=z, breadth=b)
        grid[(v, z, b)] = {w: FA.port(FA.span(T, *y)) for w, y in
                           (("all", ("2021", "2025")), ("early", ("2021", "2023")), ("late", ("2024", "2025")))}
    live_key = (1.75, -1.5, 0.10)
    for w in ("early", "late", "all"):
        for k in ("n", "pf_pct", "ret_pct"):
            vals = sorted(g[w][k] for g in grid.values()); lv = grid[live_key][w][k]
            print(f"{w:5} {k:8} min {vals[0]:7} med {vals[N // 2]:7} max {vals[-1]:7} | live {lv} (rank {1 + sum(x > lv for x in vals)}/{N})")
    key = lambda w: [grid[k][w]["pf_pct"] for k in sorted(grid)]
    print("rank corr of config PF, 2021-23 vs 2024-25:", round(rank_corr(key("early"), key("late")), 2))
    best_early = max(grid, key=lambda k: grid[k]["early"]["pf_pct"])
    print("best-PF config on 2021-23:", best_early, "early", grid[best_early]["early"]["pf_pct"], "-> 2024-25", grid[best_early]["late"]["pf_pct"],
          "rank", 1 + sum(g["late"]["pf_pct"] > grid[best_early]["late"]["pf_pct"] for g in grid.values()))

    print("\n-- B. ensemble variants (2021-25; 2026 sealed)")
    live = FA.build(AS, raw, cache); P = pool(AS, raw, cache)
    windows("LIVE-like flat", live)
    V = {}
    for nm, mv in (("all voted, size by share", 1), ("votes>=4, size by share", 4)):
        T = select(P, mv); V[nm] = vote_sized(T, norm_of(T)); windows(nm, V[nm])
        windows("   same trades flat (control)", T)
    for mv in (8, 12, 18):
        V[f"votes>={mv} flat"] = select(P, mv); windows(f"votes>={mv} flat", V[f"votes>={mv} flat"])

    print("\n-- C. bucket by vote share, trade level (no portfolio), 2021-25")
    for lbl, lo, hi in (("1-4", 1, 4), ("5-8", 5, 8), ("9-17", 9, 17), ("18-27", 18, 27)):
        for w, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = [t for t in FA.span(P, a, b) if lo <= round(t["share"] * N) <= hi]
            print(f"votes {lbl:5} {w} n={len(Q)}", sweep.stats(Q) if Q else "")

    print("\n-- D. choice on 2021-23 only: best PF among variants keeping >=90% of live 2021-23 return")
    early = lambda T: FA.port(FA.span(T, "2021", "2023")); e0 = early(live)
    ok = {k: early(T) for k, T in V.items()}
    ok = {k: p for k, p in ok.items() if p["ret_pct"] >= 0.9 * e0["ret_pct"]}
    if not ok:
        print("no eligible variant"); return
    best = max(ok, key=lambda k: ok[k]["pf_pct"])
    print("live 2021-23 PF/ret", e0["pf_pct"], e0["ret_pct"], "| eligible", list(ok), "| chosen", best, ok[best]["pf_pct"], ok[best]["ret_pct"])
    l0, l1 = (FA.port(FA.span(T, "2024", "2025")) for T in (live, V[best]))
    print("2024-25 live PF/ret", l0["pf_pct"], l0["ret_pct"], "| chosen", l1["pf_pct"], l1["ret_pct"])

    print("\n-- E. all years including 2026: flat, then with the live market tilt on top")
    for nm, T in (("LIVE-like", live), (best, V[best])):
        row(nm, T, challenger.DEF_PORT, cut); row(nm + " + live tilt", challenger.stack3cap(T), challenger.DEF_PORT, cut)

    exposure_check(AS, raw, cut, cache)

def exposure_check(AS, raw, cut, cache):
    """added after sections B-E: is the vote-sizing return just more money at work, and do the sizes carry information?"""
    live = FA.build(AS, raw, cache); P = pool(AS, raw, cache)
    for mv in (1, 4):
        T = select(P, mv); norm = norm_of(T); S = vote_sized(T, norm)
        print(f"\n-- F. votes>={mv}, size by share: norm {norm:.3f}, max multiplier {1 / norm:.2f}")
        taken = {(t["sym"], t["t"]) for t in lab.portfolio(S, **challenger.DEF_PORT)["trades"]}
        books = (("vote", [t for t in T if (t["sym"], t["t"]) in taken], lambda t: t["share"] / norm),
                 ("live", lab.portfolio(live, **challenger.DEF_PORT)["trades"], lambda t: 1.0))
        for a, b in (("2021", "2023"), ("2024", "2025"), ("2026", "2026"), ("2021", "2026")):
            for lbl, X, m in books:
                Q = FA.span(X, a, b); units = sum(m(t) for t in Q)
                print(f"  {a}-{b} {lbl} n={len(Q)} avg size {units / len(Q):.2f} size-units {units:.0f} avg pnl per size-unit {sum(m(t) * t['pnl_pct'] for t in Q) / units:.3f}%")
        row("vote + live tilt", challenger.stack3cap(S), challenger.DEF_PORT, cut)
        row("vote + live tilt 21-25", FA.span(challenger.stack3cap(S), "2021", "2025"), challenger.DEF_PORT, cut)
        row("live + live tilt 21-25", FA.span(challenger.stack3cap(live), "2021", "2025"), challenger.DEF_PORT, cut)
        for a, b in (("2021", "2023"), ("2024", "2025"), ("2021", "2025")):
            print("  shuffled shares", a, b, "percentile beaten:", shuffled_shares(FA.span(T, a, b), norm))
    for k in (1.3, 1.5, 1.7):
        row(f"live flat, every size x{k} (21-25)", [dict(t, pnl_pct=t["pnl_pct"] * k) for t in FA.span(live, "2021", "2025")], challenger.DEF_PORT, cut)

if __name__ == "__main__":
    main()
