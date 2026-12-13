"""Lab run 210: how big can the champion's positions be? Base size per trade 10 / 15 / 20 / 25 / 33% of equity, with drawdown
MARKED TO MARKET every day (earlier size grids and run 208 counted closed trades only), the live 90% gross cap, sector cap and
2% daily-loss halt. Own idea. Backtest only.
  A) the live champion (with its size tilt) on the price cache, entries up to 2025 (2026 sealed)
  B) run 208's long unseen sample (498 S&P 500 stocks, 1990-2015, close-only proxy, no tilt), plus a blow-up stress that
     turns a random share of signals into large losses (that sample holds only survivors)
    python3 lab_sizestress.py [DATA]     (DATA = folder with SP500*.rda, see lab_oos_sp500.py; without it only A runs)"""
import random, sys
from collections import defaultdict
import market

SIZES = (10, 15, 20, 25, 33)          # fixed before the first run; 10 is live
GROSS, HALT, SLOTS, PER_DAY, SECTOR_CAP = 90.0, 2.0, 12, 4, 2

def simulate(trades, closes, cal, size, gross=GROSS, halt=HALT, slots=SLOTS, per_day=PER_DAY, sector_cap=SECTOR_CAP):
    """trades: t, t_exit, sym, pnl_pct, px (signal close), score, optional m (size multiplier). closes: sym -> {date: close}.
    Exits come before entries on a date; open positions are valued at every close; no entries on a day the marked equity
    fell `halt` % or more. Equity starts at 100, sizes are a share of current equity."""
    by_day = defaultdict(list)
    for t in trades: by_day[t["t"]].append(t)
    cash, open_, taken, curve, invested = 100.0, [], [], [100.0], []
    halted = short = 0
    for d in cal:
        keep = []
        for p in open_:
            if p["t_exit"] <= d:
                p["pnl_usd"] = p["cost"] * p["pnl_pct"] / 100; cash += p["cost"] + p["pnl_usd"]
            else:
                c = closes.get(p["sym"], {}).get(d)
                if c: p["val"] = p["cost"] * c / p["px"]
                keep.append(p)
        open_ = keep
        held = sum(p["val"] for p in open_)
        cand = by_day.get(d, [])
        if cand and halt and (cash + held) / curve[-1] - 1 <= -halt / 100:
            halted += 1; cand = []
        n = 0
        for t in sorted(cand, key=lambda x: -x.get("score", 0)):
            if n >= per_day or len(open_) >= slots: break
            if t["sym"] in {p["sym"] for p in open_}: continue
            sec = market.SECTOR_OF.get(t["sym"])
            if sec and sector_cap and sum(market.SECTOR_OF.get(p["sym"]) == sec for p in open_) >= sector_cap: continue
            eq = cash + held
            want = eq * size / 100 * t.get("m", 1.0)
            budget = min(want, eq * gross / 100 - held, cash)
            if budget < want - 1e-9: short += 1          # trimmed or dropped by the gross cap / cash
            if budget <= eq * 0.01: continue
            p = dict(t, cost=budget, val=budget, wt=budget / eq)
            cash -= budget; held += budget; open_.append(p); taken.append(p); n += 1
        curve.append(cash + held); invested.append(held / (cash + held))
    return dict(taken=[t for t in taken if "pnl_usd" in t], curve=curve, days=cal, invested=invested, halted=halted, short=short)

def max_dd(v):
    peak, dd = v[0], 0.0
    for x in v:
        peak = max(peak, x); dd = max(dd, (peak - x) / peak * 100)
    return dd

def pf(T):
    w = sum(t["pnl_usd"] for t in T if t["pnl_usd"] > 0); l = -sum(t["pnl_usd"] for t in T if t["pnl_usd"] < 0)
    return round(w / l, 2) if l else (9.99 if w else 0.0)

def stats(R):
    v, T = R["curve"], R["taken"]
    years = len(R["days"]) / 252
    rets = [v[i] / v[i - 1] - 1 for i in range(1, len(v))]
    month = [v[i] / v[i - 21] - 1 for i in range(21, len(v))]
    cagr = ((v[-1] / v[0]) ** (1 / years) - 1) * 100
    dd = max_dd(v)
    return dict(n=len(T), win=100 * sum(t["pnl_pct"] > 0 for t in T) / max(1, len(T)), pf=pf(T), ret=(v[-1] / v[0] - 1) * 100,
                cagr=cagr, mdd=dd, ratio=cagr / dd if dd else 0.0, day=min(rets) * 100, month=min(month or [0]) * 100,
                inv=100 * sum(R["invested"]) / len(R["invested"]), peak_inv=100 * max(R["invested"]),
                halted=R["halted"], short=R["short"], worst=min((t["pnl_pct"] * t["wt"] for t in T), default=0))

def by_year(R):
    """year -> (equity return %, dollar PF of the trades entered that year)."""
    end = {}
    for d, x in zip(R["days"], R["curve"][1:]): end[d[:4]] = x
    out, prev = {}, R["curve"][0]
    for y in sorted(end):
        out[y] = (round((end[y] / prev - 1) * 100, 1), pf([t for t in R["taken"] if t["t"][:4] == y])); prev = end[y]
    return out

HEAD = f"  {'variant':30} | {'n':>5} {'win':>5} {'PF':>5} {'ret%':>9} {'CAGR':>5} {'mtmDD':>5} {'C/DD':>4} {'worstD':>6} {'worst21d':>8} {'inv%':>5} {'peak':>4} {'halt':>4} {'capd':>4} {'worstT':>6}"

def row(name, s):
    print(f"  {name:30} | {s['n']:5} {s['win']:5.1f} {s['pf']:5} {s['ret']:9.1f} {s['cagr']:5.1f} {s['mdd']:5.1f} {s['ratio']:4.2f} {s['day']:6.1f} "
          f"{s['month']:8.1f} {s['inv']:5.1f} {s['peak_inv']:4.0f} {s['halted']:4} {s['short']:4} {s['worst']:6.1f}", flush=True)

def report(trades, closes, cal, extra=()):
    print(HEAD); runs = {}
    for size in SIZES:
        runs[size] = simulate(trades, closes, cal, size); row(f"size {size}%" + (" (live)" if size == 10 else ""), stats(runs[size]))
    for name, size, kw in extra:
        row(name, stats(simulate(trades, closes, cal, size, **kw)))
    print("  year: equity return % / trade PF")
    for size in (10, 20, 33):
        print(f"    {size:2}%: " + "  ".join(f"{y} {r}/{p}" for y, (r, p) in by_year(runs[size]).items()))
    return runs

def blowup_stress(trades, closes, cal, rates=(0.005, 0.02), loss=-40.0, draws=100, seed=7):
    """replace a random share of signals with a `loss` % result at their exit date; same damaged signals for every size."""
    rng = random.Random(seed)
    for q in rates:
        res = defaultdict(list)
        for _ in range(draws):
            bad = [dict(t, pnl_pct=loss) if rng.random() < q else t for t in trades]
            for size in SIZES:
                s = stats(simulate(bad, closes, cal, size)); res[size].append(s)
        print(f"  {100 * q:.1f}% of signals become {loss:.0f}% ({draws} draws): size | PF med | CAGR med (5th pct) | mtmDD med (95th pct)")
        for size in SIZES:
            v = lambda k: sorted(s[k] for s in res[size])
            print(f"    {size:2}% | {v('pf')[draws // 2]:4} | {v('cagr')[draws // 2]:5.1f} ({v('cagr')[draws // 20]:5.1f}) | "
                  f"{v('mdd')[draws // 2]:5.1f} ({v('mdd')[draws * 19 // 20]:5.1f})")

def cache_part():
    import datetime, challenger, sweep
    AS, ctx = sweep.load_all()
    base = challenger.live_like(AS, ctx, tilt=False); tilted = challenger.stack3cap(base)
    price = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    T = [dict(b, px=price[b["sym"]][b["t"]], m=min(1.5, max(0.5, u["pnl_pct"] / b["pnl_pct"])) if b["pnl_pct"] else 1.0)
         for b, u in zip(base, tilted) if b["t"][:4] <= "2025"]
    cal = [d for d in AS["AAPL"]["t"] if min(t["t"] for t in T) <= d and d[:4] <= "2025"]
    cut = (datetime.date.fromisoformat(cal[-1][:10]) - datetime.timedelta(days=365)).isoformat()
    print(f"\nA) live champion on the price cache, {cal[0][:10]} to {cal[-1][:10]} (2026 sealed)")
    runs = report(T, price, cal, [("size 20%, no daily halt", 20, dict(halt=0)), ("size 20%, no sector cap", 20, dict(sector_cap=0)),
                                  ("size 10%, no daily halt", 10, dict(halt=0))])
    print("  last 12 months (trades / PF / return %): " + "  ".join(
        f"{s}%: {sum(t['t'][:10] >= cut for t in R['taken'])}/{pf([t for t in R['taken'] if t['t'][:10] >= cut])}/"
        f"{(R['curve'][-1] / R['curve'][next(i for i, d in enumerate(R['days']) if d[:10] >= cut)] - 1) * 100:.1f}" for s, R in runs.items()))

def long_part(data):
    import lab_oos as O, lab_oos_sp500 as L
    k, _, _ = O.calibrate()
    closes, sectors, idates, ic = L.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic)
    price = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    cal = [d for d in idates if d >= L.START]
    for mode in ("max2", "half_atr", "sma5"):
        T = [dict(s, px=price[s["sym"]][s["t"]]) for s in O.signals(AS, gate, mode) if s["t"] >= L.START and O.keep(s, O.FULL)]
        print(f"\nB) long sample 1990-2015, exit proxy {mode}: {len(T)} full-filter signals")
        report(T, price, cal)
        if mode == "max2": blowup_stress(T, price, cal)

if __name__ == "__main__":
    cache_part()
    if len(sys.argv) > 1: long_part(sys.argv[1])
