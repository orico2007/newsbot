"""Lab run 91 (2026-11-28): the rules.yaml `small` profile (about $1.5k, 25% x 4, 2 new/day, whole shares, no size tilt) was never
backtested at that size. Dollar-account simulator with whole-share sizing, 95% gross cap, sector cap and daily mark-to-market
drawdown, applied to the live mean-reversion setup. Own idea. Backtest only.
Not modelled: news/earnings vetoes, chart-pattern and news trades that compete for the same slots, FX/transfer fees, daily-loss halt."""
import datetime, math, random
from collections import defaultdict
import lab, sweep, challenger, market
import portfolio_test as PT
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

def live_trades(AS, ctx):
    PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}; out = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        d = t["t"][:10]; i = IX[t["sym"]].get(t["t"])
        if i is None or B.get(d, (0, 0))[0] < .10: continue
        v = challenger.vol60(AS[t["sym"]], i)
        if v is None or v < 1.75 or i < 20 or zreg(AS[t["sym"]], i, 20) >= -1.5: continue
        out.append(dict(t, px=AS[t["sym"]]["c"][i], score=-F.get((t["sym"], t["t"]), {}).get("m3", 0)))
    return out

def simulate(trades, closes, cal, cash0=1500.0, size_pct=25.0, max_pos=4, per_day=2, gross_pct=95.0, whole=True,
             sector_cap=2, shuffle=None):
    """trades need t, t_exit, sym, pnl_pct, px (entry price), score. closes: sym -> {date: close}. cal: ordered dates.
    Exits happen before entries on the same date (as in lab.portfolio). Returns dict with taken trades and the daily equity curve."""
    by_day = defaultdict(list)
    for t in trades: by_day[t["t"]].append(t)
    cash, open_, taken, curve, skipped = float(cash0), [], [], [], 0
    last = {}
    for d in cal:
        keep = []
        for p in open_:
            if p["t_exit"] <= d:
                cash += p["cost"] * (1 + p["pnl_pct"] / 100); p["pnl_usd"] = p["cost"] * p["pnl_pct"] / 100
            else:
                c = closes.get(p["sym"], {}).get(d)
                if c: last[id(p)] = p["qty"] * c
                keep.append(p)
        open_ = keep
        held = lambda: sum(last.get(id(p), p["cost"]) for p in open_)
        cand = by_day.get(d, [])
        if cand:
            if shuffle: cand = cand[:]; shuffle.shuffle(cand)
            else: cand = sorted(cand, key=lambda x: -x.get("score", 0))
            n = 0
            for t in cand:
                if n >= per_day or len(open_) >= max_pos: break
                if t["sym"] in {p["sym"] for p in open_}: continue
                sec = market.SECTOR_OF.get(t["sym"])
                if sec and sector_cap and sum(market.SECTOR_OF.get(p["sym"]) == sec for p in open_) >= sector_cap: continue
                gross = held(); eq = cash + gross
                budget = min(eq * size_pct / 100, eq * gross_pct / 100 - gross, cash)
                qty = math.floor(budget / t["px"]) if whole else max(0.0, budget) / t["px"]
                if qty <= 0 or qty * t["px"] < 1: skipped += 1; continue
                p = dict(t, qty=qty, cost=qty * t["px"], wt=qty * t["px"] / eq)
                cash -= p["cost"]; open_.append(p); taken.append(p); n += 1
        curve.append((d, cash + held()))
    return {"taken": taken, "curve": curve, "skipped": skipped, "cash0": cash0}

def pf(T):
    w = sum(t["pnl_usd"] for t in T if t["pnl_usd"] > 0); l = -sum(t["pnl_usd"] for t in T if t["pnl_usd"] < 0)
    return round(w / l, 2) if l else (9.99 if w else 0.0)

def max_dd(values):
    peak, dd = values[0], 0.0
    for v in values: peak = max(peak, v); dd = max(dd, (peak - v) / peak * 100)
    return dd

def stats(R, cut):
    T = [t for t in R["taken"] if "pnl_usd" in t]; eq = [v for _, v in R["curve"]]
    ys = sorted({t["t"][:4] for t in T})
    return dict(n=len(T), win=round(100 * sum(t["pnl_pct"] > 0 for t in T) / max(1, len(T)), 1), pf=pf(T),
                ret=round((eq[-1] / R["cash0"] - 1) * 100, 1), mdd=round(max_dd([R["cash0"]] + eq), 1),
                l12=pf([t for t in T if t["t"][:10] >= cut]), l12n=sum(t["t"][:10] >= cut for t in T),
                skipped=R["skipped"], wt=round(100 * sum(t["wt"] for t in T) / max(1, len(T)), 1),
                worst=round(min([t["pnl_pct"] * t["wt"] for t in T], default=0), 1),
                early=pf([t for t in T if t["t"][:4] <= "2023"]), late=pf([t for t in T if "2024" <= t["t"][:4] <= "2025"]),
                years={y: pf([t for t in T if t["t"][:4] == y]) for y in ys})

def show(name, s):
    print(f"{name:34} n={s['n']:3} win={s['win']:5} PF={s['pf']:5} ret={s['ret']:6} mtmDD={s['mdd']:5} L12={s['l12']}({s['l12n']}) "
          f"skip={s['skipped']:3} avgWt={s['wt']:4} worstTrade%eq={s['worst']:5} e21-23={s['early']} l24-25={s['late']} | "
          + " ".join(f"{y}:{v}" for y, v in s["years"].items()), flush=True)

def load():
    AS, ctx = sweep.load_all(); bars = lab.load_bars()
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    return AS, ctx, bars, closes

if __name__ == "__main__":
    AS, ctx, bars, closes = load(); T = live_trades(AS, ctx)
    start = min(t["t"] for t in T)
    cal = [d for d in AS["AAPL"]["t"] if d >= start]
    cut = (datetime.date.fromisoformat(cal[-1][:10]) - datetime.timedelta(days=365)).isoformat()
    print("data through", cal[-1][:10], "signals", len(T), "first", start[:10])
    run = lambda **kw: stats(simulate(T, closes, cal, **kw), cut)
    nv = 0
    print("\n-- reference and exact small profile")
    show("standard $100k 10%x12 4/day", run(cash0=1e5, size_pct=10, max_pos=12, per_day=4)); nv += 1
    for c in (1400, 1600, 2000, 3000, 5000, 100000):
        show(f"small ${c} 25%x4 2/day", run(cash0=c)); nv += 1
    show("small $1500 FRACTIONAL (ideal)", run(whole=False)); nv += 1
    show("small $1500 25%x4 2/day", run()); nv += 1
    print("\n-- alternatives at $1500 (whole shares)")
    for sz, mp, pdn in ((33, 3, 2), (50, 2, 1), (25, 4, 1), (25, 4, 4), (20, 5, 2), (16, 6, 2), (12.5, 8, 4), (10, 12, 4)):
        show(f"$1500 {sz}%x{mp} {pdn}/day", run(size_pct=sz, max_pos=mp, per_day=pdn)); nv += 1
    show("$1500 25%x4 gross cap 100", run(gross_pct=100)); nv += 1
    show("$1500 25%x4 no sector cap", run(sector_cap=0)); nv += 1
    print("variants tried:", nv)

    print("\n-- account-size sweep $1200..$2000 step 50 (path sensitivity), 25%x4 vs 20%x5 vs 12.5%x8")
    for sz, mp, pdn in ((25, 4, 2), (33, 3, 2), (20, 5, 2), (12.5, 8, 4)):
        rs = [run(cash0=c, size_pct=sz, max_pos=mp, per_day=pdn) for c in range(1200, 2001, 50)]
        for k in ("ret", "mdd", "pf", "n"):
            v = sorted(r[k] for r in rs); print(f"  {sz}%x{mp} {k}: min {v[0]} med {v[len(v)//2]} max {v[-1]}")

    print("\n-- random same-day pick order, 300 draws, $1500")
    for nm, kw in (("25%x4", {}), ("20%x5", dict(size_pct=20, max_pos=5)), ("standard $100k", dict(cash0=1e5, size_pct=10, max_pos=12, per_day=4))):
        rs = [run(shuffle=random.Random(k), **kw) for k in range(300)]
        for k in ("ret", "mdd", "pf"):
            v = sorted(r[k] for r in rs); print(f"  {nm} {k}: p5 {v[15]} med {v[150]} p95 {v[285]}")

    print("\n-- fresh start at the first session of each year (what a new small account would have seen in its first 12 months)")
    for y in range(2021, 2027):
        c2 = [d for d in cal if f"{y}-01-01" <= d[:10] <= f"{y}-12-31"]
        if not c2: continue
        T2 = [t for t in T if t["t"][:4] == str(y)]
        for nm, kw in (("small $1500", {}), ("standard", dict(cash0=1e5, size_pct=10, max_pos=12, per_day=4))):
            s = stats(simulate(T2, closes, c2, **kw), cut)
            print(f"  {y} {nm:12} n={s['n']:3} ret={s['ret']:6} mtmDD={s['mdd']:5} PF={s['pf']}")

    print("\n-- loss tail: bootstrap of calendar-month returns (20k paths of 12 months)")
    for nm, kw in (("small $1500", {}), ("$1500 12.5%x8", dict(size_pct=12.5, max_pos=8, per_day=4)), ("standard", dict(cash0=1e5, size_pct=10, max_pos=12, per_day=4))):
        R = simulate(T, closes, cal, **kw); me = {}
        for d, v in R["curve"]: me[d[:7]] = v
        vals = [R["cash0"]] + [me[m] for m in sorted(me)]; mr = [b / a - 1 for a, b in zip(vals, vals[1:])]
        rng = random.Random(7); res, dds = [], []
        for _ in range(20000):
            e, path = 1.0, [1.0]
            for _m in range(12): e *= 1 + rng.choice(mr); path.append(e)
            res.append((e - 1) * 100); dds.append(max_dd(path))
        res.sort(); dds.sort()
        print(f"  {nm:14} 12m ret p5 {res[1000]:.1f} med {res[10000]:.1f} p95 {res[19000]:.1f} | P(losing year) {100*sum(r<0 for r in res)/20000:.0f}% | monthEndDD p95 {dds[19000]:.1f} | worst month {100*min(mr):.1f}")

    print("\n-- affordability at the latest close (slot budget $375 = 25% of $1500)")
    U = {s: A["c"][-1] for s, A in AS.items() if s not in market.SECTORS and s not in ("SPY", "QQQ", "IWM", "DIA", "VIXY")}
    for b in (300, 375, 500, 1250):
        print(f"  price <= ${b}: {sum(p <= b for p in U.values())}/{len(U)}")
    exp = sum(t["px"] > 375 for t in T)
    print(f"  historical signals with split-adjusted entry price > $375: {exp}/{len(T)}")
    for nm, f in (("signals px<=375", lambda t: t["px"] <= 375), ("signals px>375", lambda t: t["px"] > 375)):
        a = [t["pnl_pct"] for t in T if f(t)]
        if a:
            w = sum(x for x in a if x > 0); l = -sum(x for x in a if x < 0); print(f"  {nm}: n={len(a)} mean={sum(a)/len(a):.2f}% PF={w/l if l else 9.99:.2f}")
