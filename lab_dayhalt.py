"""Lab run 107 (2026-11-30): the live DAILY-LOSS HALT. risk.evaluate_entry refuses every new entry for the rest of the day once
account equity is down account.max_daily_loss_pct (2%) from the prior close. mean-reversion entries are made ~15 min before the
close, often on selloff days when held positions are falling. No backtest models this. Own idea. Backtest only.
Modelled: the mr book marked to market on daily closes. Not modelled: news/earnings vetoes, fills, real non-mr positions."""
import datetime, math, random, statistics
from collections import defaultdict
import lab, challenger, market
from lab_smallacct import simulate, pf, max_dd, load
from lab_slots import random_books

def halted(day_chg_pct, limit):
    """same comparison as risk.evaluate_entry; limit None = no halt"""
    return limit is not None and day_chg_pct <= -limit

def sim(trades, closes, cal, limit=None, lows=None, extra=None, cash0=100000.0, size_pct=10.0, max_pos=12, per_day=4,
        gross_pct=90.0, whole=True, sector_cap=2):
    """lab_smallacct.simulate plus the halt and an optional per-trade size multiplier t['mult'].
    lows: sym->{date: low}: test the halt at the book's worst intraday mark (all lows at once, an upper bound).
    extra: date->day change in % of equity from positions of OTHER strategies.
    Returns also blocked trades (signal days that were halted) and the day changes."""
    by_day = defaultdict(list)
    for t in trades: by_day[t["t"]].append(t)
    cash, open_, taken, curve, blocked, chg, skipped = float(cash0), [], [], [], [], {}, 0
    last, prev = {}, float(cash0)
    for d in cal:
        low_eq = None
        if lows is not None:
            low_eq = cash + sum(p["qty"] * lows.get(p["sym"], {}).get(d, last.get(id(p), p["cost"]) / p["qty"]) for p in open_)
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
        eq_now = cash + held()
        x = (extra or {}).get(d, 0.0)
        dc = (eq_now / prev - 1) * 100 + x
        if low_eq is not None: dc = min(dc, (low_eq / prev - 1) * 100 + x)
        chg[d] = dc
        cand = sorted(by_day.get(d, []), key=lambda t: -t.get("score", 0))
        if cand and halted(dc, limit):
            blocked += cand
        else:
            n = 0
            for t in cand:
                if n >= per_day or len(open_) >= max_pos: break
                if t["sym"] in {p["sym"] for p in open_}: continue
                sec = market.SECTOR_OF.get(t["sym"])
                if sec and sector_cap and sum(market.SECTOR_OF.get(p["sym"]) == sec for p in open_) >= sector_cap: continue
                gross = held(); eq = cash + gross
                budget = min(eq * size_pct * t.get("mult", 1.0) / 100, eq * gross_pct / 100 - gross, cash)
                qty = math.floor(budget / t["px"]) if whole else max(0.0, budget) / t["px"]
                if qty <= 0 or qty * t["px"] < 1: skipped += 1; continue
                p = dict(t, qty=qty, cost=qty * t["px"], wt=qty * t["px"] / eq)
                cash -= p["cost"]; open_.append(p); taken.append(p); n += 1
        prev = cash + held(); curve.append((d, prev))
    return {"taken": taken, "curve": curve, "blocked": blocked, "chg": chg, "cash0": cash0, "skipped": skipped}

def window_ret(R, a, b):
    base, end = R["cash0"], None
    for d, v in R["curve"]:
        if d[:4] < a: base = v
        elif d[:4] <= b: end = v
    return round((end / base - 1) * 100, 1) if end else None

def stats(R, cut):
    T = [t for t in R["taken"] if "pnl_usd" in t]; eq = [v for _, v in R["curve"]]
    sp = lambda a, b: [t for t in T if a <= t["t"][:4] <= b]
    return dict(n=len(T), win=round(100 * sum(t["pnl_pct"] > 0 for t in T) / max(1, len(T)), 1), pf=pf(T),
                ret=round((eq[-1] / R["cash0"] - 1) * 100, 1), dd=round(max_dd([R["cash0"]] + eq), 1),
                l12=pf([t for t in T if t["t"][:10] >= cut]), l12n=sum(t["t"][:10] >= cut for t in T),
                years="/".join(str(pf(sp(y, y))) if sp(y, y) else "-" for y in map(str, range(2021, 2027))),
                early=f"{pf(sp('2021', '2023'))}/{window_ret(R, '2021', '2023')}",
                late=f"{pf(sp('2024', '2025'))}/{window_ret(R, '2024', '2025')}",
                worst_day=round(min(R["chg"].values()), 1))

HEAD = "| Variant | Trades | Win % | PF $ | Return % | MTM DD % | L12 PF (n) | PF 2021..2026 | 21-23 PF/ret | 24-25 PF/ret |\n|---|---|---|---|---|---|---|---|---|---|"
def show(name, s):
    print(f"| {name} | {s['n']} | {s['win']} | {s['pf']} | {s['ret']} | {s['dd']} | {s['l12']} ({s['l12n']}) | {s['years']} | {s['early']} | {s['late']} |", flush=True)

def q(xs, p):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))]

if __name__ == "__main__":
    AS, ctx, bars, closes = load()
    lows = {s: dict(zip(A["t"], A["l"])) for s, A in AS.items()}
    flat = challenger.live_like(AS, ctx, tilt=False); tilted = challenger.stack3cap(flat)
    px = {(s, A["t"][i]): A["c"][i] for s, A in AS.items() for i in range(len(A["c"]))}
    flat = [dict(t, px=px[(t["sym"], t["t"])]) for t in flat]
    # size multiplier recovered from the size-weighted PnL; trade PnL itself stays unweighted
    tilt = [dict(f, mult=(w["pnl_pct"] / f["pnl_pct"]) if f["pnl_pct"] else 1.0) for f, w in zip(flat, tilted)]
    start = min(t["t"] for t in flat)
    cal = [d for d in AS["AAPL"]["t"] if d >= start]
    cut = (datetime.date.fromisoformat(cal[-1][:10]) - datetime.timedelta(days=365)).isoformat()
    print("data through", cal[-1][:10], "signals", len(flat))
    a = simulate(flat, closes, cal, cash0=1e5, size_pct=10, max_pos=12, per_day=4, gross_pct=90)
    b = sim(flat, closes, cal)
    assert a["curve"] == b["curve"] and len(a["taken"]) == len(b["taken"]), "sim() without halt must equal lab_smallacct.simulate"
    profiles = {"standard LIVE TILT $100k 10%x12": (tilt, {}), "standard flat $100k 10%x12": (flat, {}),
                "small $1500 25%x4 2/day (flat)": (flat, dict(cash0=1500.0, size_pct=25, max_pos=4, per_day=2, gross_pct=95))}
    LIMITS = (None, 3.0, 2.0, 1.5, 1.0)
    for name, (S, kw) in profiles.items():
        print(f"\n### A. {name}: halt limit, tested on the mr book at the decision-day close"); print(HEAD)
        for L in LIMITS: show("no halt (what backtests assume)" if L is None else f"halt at -{L}%" + (" (LIVE)" if L == 2 else ""), stats(sim(S, closes, cal, limit=L, **kw), cut))
        for L in (3.0, 2.0): show(f"UPPER BOUND halt -{L}% at all-lows intraday mark", stats(sim(S, closes, cal, limit=L, lows=lows, **kw), cut))
        base = sim(S, closes, cal, **kw)
        days = sorted(base["chg"])
        print("day change of the mr book (no halt): worst", round(min(base["chg"].values()), 2),
              "| sessions <= -1/-1.5/-2/-3%:", [sum(base["chg"][d] <= -x for d in days) for x in (1, 1.5, 2, 3)], "of", len(days))
        # fixed-path split: which signals fall on halt days in the no-halt book
        taken = [t for t in base["taken"] if "pnl_usd" in t]
        for L in (2.0, 1.0):
            for lab_, g in ((f"entered on days <= -{L}%", [t for t in taken if base["chg"][t["t"]] <= -L]), (f"entered on other days", [t for t in taken if base["chg"][t["t"]] > -L])):
                if g:
                    m = [t["pnl_pct"] for t in g]; w = sum(x for x in m if x > 0); l = -sum(x for x in m if x < 0)
                    print(f"  {lab_}: n={len(g)} days={len({t['t'] for t in g})} win={100*sum(x>0 for x in m)/len(m):.0f}% mean={sum(m)/len(m):.2f}% PF={w/l if l else 9.99:.2f} | years " + " ".join(f"{y}:{sum(t['t'][:4]==y for t in g)}" for y in map(str, range(2021, 2027))))
    # B: other strategies' positions add to the account's day change
    from rules_loader import load_rules
    pool = load_rules()["swing"]["watchlist"]
    days_all = AS["AAPL"]["t"]; prevd = {d: days_all[i - 1] for i, d in enumerate(days_all) if i}
    DRAWS = 200
    print(f"\n### B. LIVE TILT: other strategies' longs (random watchlist stocks, mean life 15 sessions) move account equity too; they take no mr slots here. {DRAWS} draws, median [p10, p90]")
    for m, w in ((4, 3.0), (6, 3.0), (8, 4.0)):
        rng = random.Random(100 + m); R = defaultdict(list)
        for _ in range(DRAWS):
            books = random_books(cal, list(pool), m, rng)
            extra = {}
            for k in range(1, len(cal)):
                d, p = cal[k], cal[k - 1]
                extra[d] = sum(w * (closes[s][d] / closes[s][p] - 1) for s in books[p] if d in closes.get(s, {}) and p in closes[s])
            for L in (None, 2.0):
                r = sim(tilt, closes, cal, limit=L, extra=extra); s = stats(r, cut)
                for key in ("n", "pf", "ret", "dd", "l12"): R[(L, key)].append(s[key])
                if L: R["blk"].append(len(r["blocked"]))
            R["dret"].append(R[(2.0, "ret")][-1] - R[(None, "ret")][-1])
        f = lambda k: f"{q(R[k], .5)} [{q(R[k], .1)}, {q(R[k], .9)}]"
        print(f"{m} others x {w}% (= {m*w:.0f}% gross): blocked signals {f('blk')} | trades {f((None,'n'))} -> {f((2.0,'n'))} | PF {f((None,'pf'))} -> {f((2.0,'pf'))} | "
              f"ret {f((None,'ret'))} -> {f((2.0,'ret'))} | paired ret change {round(q(R['dret'],.5),1)} [{round(q(R['dret'],.1),1)}, {round(q(R['dret'],.9),1)}] | DD {q(R[(None,'dd')],.5)} -> {q(R[(2.0,'dd')],.5)}", flush=True)
