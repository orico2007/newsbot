"""Daily round 2026-12-05: how many LIVE mean-reversion trades are needed before live results can be judged against the backtest?
(own idea). Resamples whole entry days (signals cluster by day) from the champion's 2021-25 signals (2026 sealed) and,
as the "edge has gone" comparison, from the weak setup without the vol60 and zreg filters. Flat size. Backtest only; nothing is tuned.
Usage: python3 lab_tripwire.py"""
import random

SIZES = (5, 10, 20, 30, 50, 100)
DRAWS = 4000

def by_day(trades):
    d = {}
    for t in trades: d.setdefault(t["t"][:10], []).append(t["pnl_pct"])
    return list(d.values())

def sample(days, n, rng):
    """n trade results drawn as whole entry days with replacement (the last day is cut to fit)."""
    out = []
    while len(out) < n: out += rng.choice(days)
    return out[:n]

def win_rate(p): return 100.0 * sum(1 for x in p if x > 0) / len(p)

def profit_factor(p):
    loss = -sum(x for x in p if x < 0)
    return sum(x for x in p if x > 0) / loss if loss else float("inf")

def draws(days, n, k=DRAWS, seed=1):
    rng = random.Random(seed)
    return [sample(days, n, rng) for _ in range(k)]

def quantile(v, p): v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))]

def tripwire(good, weak, n, alpha=0.05, k=DRAWS):
    """per metric: the level a healthy setup falls below only `alpha` of the time, and how often the weak setup falls below it."""
    g, w = draws(good, n, k, 1), draws(weak, n, k, 2)
    out = {}
    for name, f in (("win", win_rate), ("pf", profit_factor), ("avg", lambda p: sum(p) / len(p))):
        line = quantile([f(s) for s in g], alpha)
        out[name] = dict(line=line, caught=sum(1 for s in w if f(s) < line) / len(w))
    return out

if __name__ == "__main__":
    import sweep, challenger, research, lab_breadth, lab_sector, lab_filteraudit as FA
    import portfolio_test as PT
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    cache = {}
    good = FA.span(FA.build(AS, raw, cache), "2021", "2025")
    weak = FA.span(FA.build(AS, raw, cache, vol=None, z=None), "2021", "2025")
    for name, T in (("champion", good), ("no vol60 / zreg filter", weak)):
        p = [t["pnl_pct"] for t in T]
        print(f"{name}: signals {len(p)}, days {len(by_day(T))}, win {win_rate(p):.1f}%, PF {profit_factor(p):.2f}, avg {sum(p)/len(p):+.2f}%, per year ~{len(p)/5:.0f}")
    print("\n| Live trades | 5% line: win % | PF | avg % | weak setup caught: win | PF | avg |\n|---|---|---|---|---|---|---|")
    for n in SIZES:
        r = tripwire(by_day(good), by_day(weak), n)
        print(f"| {n} | {r['win']['line']:.0f} | {r['pf']['line']:.2f} | {r['avg']['line']:+.2f} | {r['win']['caught']:.0%} | {r['pf']['caught']:.0%} | {r['avg']['caught']:.0%} |")
