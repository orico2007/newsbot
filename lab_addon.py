"""Lab run 137 (2026-12-04): add a second unit when a stock that is already held fires the live setup again (own idea).
Live and lab.portfolio skip any signal for a held symbol. Fixed before the first run: PRIMARY = one add-on (max 2 units
per symbol), any later signal while the first unit is open, same size and tilt as a normal entry, own 4 ATR stop and
7-day hold; the add-on uses a slot and counts toward the sector cap. Candidate only if it beats the champion on PF,
return, last 12 months and all but one non-2022 year, AND returns more than the champion simply sized up to the same
capital. 2026 sealed."""
import random, statistics
from collections import defaultdict
import lab, sweep, challenger, research, market
import portfolio_test as PT

END = "2026"
YEARS = ("2021", "2022", "2023", "2024", "2025")

def take(trades, units=1, max_pos=12, per_day=4, sector_cap=2, add_in_cap=True, add_ok=None, add_size=1.0):
    """lab.portfolio's selection, allowing up to `units` open entries per symbol. add_ok(new, open_entries) filters
    add-ons; add_size scales them (pnl_pct is size-weighted). add_in_cap=False: an add-on ignores the sector cap and
    does not count toward it (live holds one position per symbol). Returns taken trades, each with `unit` (1 = first)."""
    by_day = defaultdict(list)
    for t in trades: by_day[t["t"]].append(t)
    open_pos, taken = [], []
    for d in sorted(by_day):
        open_pos = [p for p in open_pos if p["t_exit"] > d]
        n = 0
        for t in sorted(by_day[d], key=lambda x: -x.get("score", 0)):
            if n >= per_day or len(open_pos) >= max_pos: break
            mine = [p for p in open_pos if p["sym"] == t["sym"]]
            if len(mine) >= units or any(p["t"] == d for p in mine): continue
            if mine and add_ok and not add_ok(t, mine): continue
            sec = market.SECTOR_OF.get(t["sym"])
            if sec and sector_cap and (add_in_cap or not mine):
                held = sum(market.SECTOR_OF.get(p["sym"]) == sec and (add_in_cap or p["unit"] == 1) for p in open_pos)
                if held >= sector_cap: continue
            u = dict(t, unit=len(mine) + 1)
            if mine and add_size != 1.0: u.update(pnl_pct=t["pnl_pct"] * add_size, size=add_size)
            open_pos.append(u); taken.append(u); n += 1
    return taken

def summary(taken, size_pct=10.0):
    """compounding at exit and realized-only drawdown, exactly as lab.portfolio."""
    eq, peak, mdd = 100.0, 100.0, 0.0
    T = sorted(taken, key=lambda t: t["t_exit"])
    for t in T:
        eq *= 1 + size_pct / 100 * t["pnl_pct"] / 100; peak = max(peak, eq); mdd = max(mdd, (peak - eq) / peak * 100)
    s = research.stat(T)
    return dict(n=s["n"], win=s["win"], pf=s["pf_pct"], avg=s["avg_pct"], ret=round(eq - 100, 1), mdd=round(mdd, 1))

def pf(T): return research.stat(T)["pf_pct"] if T else None

def row(name, T, size_pct=10.0):
    s = summary(T, size_pct)
    a = [t for t in T if t["t"][:4] <= "2023"]; b = [t for t in T if t["t"][:4] >= "2024"]
    yrs = " ".join(f"{pf([t for t in T if t['t'][:4] == y])}({sum(t['t'][:4] == y for t in T)})" for y in YEARS)
    print(f"{name:44} n={s['n']:4} win={s['win']:5} pf={s['pf']:5} avg={s['avg']:5} ret={s['ret']:6} dd={s['mdd']:4} adds={sum(t.get('unit', 1) > 1 for t in T):3} | {pf(a)} / {pf(b)} | {yrs}", flush=True)
    return s

def deployed(T): return sum(t.get("size", 1.0) for t in T)

def mtm(trades, closes, cal, units=1, size_pct=10.0, gross_pct=90.0, tilt_of=None):
    """daily mark-to-market account (fractional shares), 12 slots, 4/day, 2 per sector, gross cap; returns
    (return %, max drawdown %, largest share of equity bought in one symbol)."""
    by_day = defaultdict(list)
    for t in trades: by_day[t["t"]].append(t)
    cash, open_, curve, top = 100.0, [], [100.0], 0.0
    for d in cal:
        keep = []
        for p in open_:
            if p["t_exit"] <= d: cash += p["cost"] * (1 + p["raw"] / 100)
            else:
                c = closes[p["sym"]].get(d)
                if c: p["val"] = p["cost"] * c / p["px"]
                keep.append(p)
        open_ = keep; n = 0
        for t in sorted(by_day.get(d, []), key=lambda x: -x.get("score", 0)):
            if n >= 4 or len(open_) >= 12: break
            mine = [p for p in open_ if p["sym"] == t["sym"]]
            if len(mine) >= units: continue
            sec = market.SECTOR_OF.get(t["sym"])
            if sec and sum(market.SECTOR_OF.get(p["sym"]) == sec for p in open_) >= 2: continue
            gross = sum(p["val"] for p in open_); eq = cash + gross
            w = size_pct / 100 * (tilt_of(t) if tilt_of else 1.0)
            cost = min(eq * w, eq * gross_pct / 100 - gross, cash)
            if cost <= 0.01: continue
            open_.append(dict(sym=t["sym"], t_exit=t["t_exit"], raw=t["raw"], px=closes[t["sym"]][d], cost=cost, val=cost))
            cash -= cost; n += 1
            top = max(top, sum(p["val"] for p in open_ if p["sym"] == t["sym"]) / eq)
        curve.append(cash + sum(p["val"] for p in open_))
    peak, dd = curve[0], 0.0
    for v in curve: peak = max(peak, v); dd = max(dd, (peak - v) / peak * 100)
    return round(curve[-1] - 100, 1), round(dd, 1), round(top * 100, 1)

def main():
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; PT.gate_ok = challenger.gate2
    print("data through", spy[-1]["t"][:10], "(2026 dropped)")
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    flat_all = challenger.live_like(AS, ctx, tilt=False)
    tilted_all = challenger.live_like(AS, ctx)
    for a, b in zip(tilted_all, flat_all):   # remember the live size multiplier and the unweighted result
        a["raw"] = b["pnl_pct"]; b["raw"] = b["pnl_pct"]
        a["size"] = a["pnl_pct"] / b["pnl_pct"] if b["pnl_pct"] else 1.0
    live = [t for t in tilted_all if "2021" <= t["t"][:4] < END]
    flat = [t for t in flat_all if "2021" <= t["t"][:4] < END]
    close = lambda t: AS[t["sym"]]["c"][IX[t["sym"]][t["t"]]]
    lower = lambda t, m: close(t) < close(m[0])
    higher = lambda t, m: close(t) >= close(m[0])
    gap = lambda t, m: IX[t["sym"]][t["t"]] - IX[t["sym"]][m[-1]["t"]] >= 2

    ref = lab.portfolio(live, **challenger.DEF_PORT); mine = take(live)
    assert sorted((t["sym"], t["t"]) for t in ref["trades"]) == sorted((t["sym"], t["t"]) for t in mine)

    for label, S in (("tilted (as live)", live), ("flat size", flat)):
        print(f"== {label}; signals {len(S)}")
        base = take(S); row("champion (no add-ons)", base)
        P = take(S, units=2); row("PRIMARY: one add-on", P)
        row("  only the add-on units", [t for t in P if t["unit"] > 1])
        row("add-on only if close below first entry", take(S, units=2, add_ok=lower))
        row("add-on only if close at/above first entry", take(S, units=2, add_ok=higher))
        row("add-on only 2+ days after the last unit", take(S, units=2, add_ok=gap))
        row("add-on at half size", take(S, units=2, add_size=0.5))
        row("add-on ignores sector cap", take(S, units=2, add_in_cap=False))
        row("up to two add-ons (3 units)", take(S, units=3))
        # same capital without add-ons: champion sized up (tilted deployed size = sum of multipliers)
        k = deployed(P) / deployed(base)
        row(f"champion sized x{k:.3f} (same capital)", base, 10 * k)

    # per-signal: first signal vs repeat signal, no portfolio limits
    openx = {}; first, rep = [], []
    for t in sorted(flat, key=lambda x: x["t"]):
        s = t["sym"]
        if s in openx and openx[s] > t["t"]: rep.append(t)
        else: first.append(t); openx[s] = t["t_exit"]
    print("== all signals, no portfolio (flat)")
    row("first signals", first); row("repeat signals while the first is open", rep)
    for nm, G in (("first", first), ("repeat", rep)):
        print(f"  {nm}: n={len(G)} avg {statistics.mean(t['pnl_pct'] for t in G):+.2f}% worst {min(t['pnl_pct'] for t in G):.1f}%")
    # day-block bootstrap: repeat minus first average (90% interval)
    days = defaultdict(list)
    for t in first: days[t["t"]].append((0, t["pnl_pct"]))
    for t in rep: days[t["t"]].append((1, t["pnl_pct"]))
    keys = sorted(days); rng = random.Random(1); diffs = []
    for _ in range(4000):
        x = ([], [])
        for _k in keys:
            for g, v in days[rng.choice(keys)]: x[g].append(v)
        if x[0] and x[1]: diffs.append(statistics.mean(x[1]) - statistics.mean(x[0]))
    diffs.sort()
    print(f"  repeat - first: {statistics.mean(t['pnl_pct'] for t in rep) - statistics.mean(t['pnl_pct'] for t in first):+.2f}% "
          f"(90% {diffs[len(diffs)//20]:+.2f} .. {diffs[-len(diffs)//20]:+.2f}); repeat entry dates: {len({t['t'] for t in rep})}; "
          f"months: {len({t['t'][:7] for t in rep})}")

    # daily mark-to-market with the 90% gross cap
    cal = [b["t"] for b in spy]; cal = [d for d in next(iter([AS["SPY"]["t"]] if "SPY" in AS else [cal])) if "2021" <= d[:4] < END]
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    print("== daily mark-to-market, 90% gross cap, 2021-25")
    for label, S, tl in (("tilted", live, lambda t: t["size"]), ("flat", flat, None)):
        for nm, u, sz in (("champion", 1, 10.0), ("one add-on", 2, 10.0), ("champion sized x1.2", 1, 12.0)):
            r, dd, top = mtm(S, closes, cal, units=u, size_pct=sz, tilt_of=tl)
            print(f"  {label:6} {nm:22} ret={r:6} mtmDD={dd:5} largest single-name share={top}%")

if __name__ == "__main__":
    main()
