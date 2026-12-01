"""Lab run 109 (2026-12-01): the REAL chart-pattern swing book, rebuilt from the live detectors and gates, instead of the random
"other positions" of lab run 105. Questions: what does the book earn on its own, is it open when mean-reversion (mr) signals
fire, and what does mr get under different slot / sector-cap sharing rules? Own idea. Backtest only.
Not modelled: news veto, revenue filter, earnings blackout, kill switch, the 'most active' extra symbols, the fundamental
scan strategy, news trades, structure-based trailing, whole shares. Detector on/off lists are today's data/backtest.json
(chosen on this same history, so the pattern book is FLATTERED)."""
import datetime, json, pickle, random, statistics, sys
from collections import defaultdict
import lab, sweep, challenger, research, market, patterns, tools, timeframes as tf
from indicators import atr as _atr, pct_return
from scoring import confluence, size_mult
from rules_loader import load_rules

SLIP, HOLD, WINDOW = 0.05, 21, 620          # live asks for 900 calendar days of bars (~620 sessions)

def collect(args):
    """every long daily + weekly detector signal for one symbol, with the tool count the live bot would compute."""
    sym, bars, disabled, off_sides = args
    det = {n: False for n in disabled}; out = []
    for i in range(210, len(bars)):
        if bars[i]["t"][:10] < "2021-01-01": continue
        d = bars[max(0, i + 1 - WINDOW):i + 1]
        sigs = patterns.detect_all(d, det or None, {"rs": 0.0}, shorts=False)
        w = tf.resample_weekly(d)
        if len(w) >= 60:
            for s in patterns.detect_all(w, det or None, {"rs": 0.0}, shorts=False):
                s.name += "_W"; s.quality = min(1.0, s.quality + 0.1); sigs.append(s)
        sigs = [s for s in sigs if f"{s.name.replace('_15m', '').replace('_W', '')}:long" not in off_sides]
        if not sigs: continue
        htf = tf.htf_points(d, "long"); a = _atr(d)
        for s in sigs:
            out.append({"sym": sym, "i": i, "t": bars[i]["t"][:10], "p": s.name, "q": s.quality, "vol": bool(s.volume_ok),
                        "stop": s.stop, "target": s.target, "tools": tools.count(s, d)[0], "htf": htf, "atr": a})
    return out

def market_state(bars, days):
    """per session: (regime, leading sectors, lagging sectors, SPY 60d return) as Market.refresh would see them."""
    spy = bars["SPY"]; ix = {e: {b["t"][:10]: k for k, b in enumerate(bars[e])} for e in market.SECTORS if e in bars}
    pos = {b["t"][:10]: k for k, b in enumerate(spy)}; out = {}
    for d in days:
        k = pos[d]; sl = spy[max(0, k - 620):k + 1]
        ranked = [r["etf"] for r in market.rank_sectors({e: bars[e][max(0, m[d] - 120):m[d] + 1] for e, m in ix.items() if d in m}, sl)]
        out[d] = (market.regime(sl), set(ranked[:3]), set(ranked[-3:]), pct_return([b["c"] for b in sl], 60) or 0.0)
    return out

def score(rec, state, closes_i):
    """(passes, confluence) with the live market/sector veto, tool count and min_confluence 45."""
    regime, top, bottom, spy60 = state; sec = market.SECTOR_OF.get(rec["sym"])
    if sec in bottom or (regime == "bear" and sec not in top): return False, 0.0
    pts = (0.4 if regime == "bull" else -0.4 if regime == "bear" else 0.0) + (0.6 if sec in top else 0.0)
    pts += 0.5 * rec["htf"]
    nt = rec["tools"] + (1 if rec["htf"] > 0 else 0) + (1 if pts - 0.5 * rec["htf"] > 0 else 0)
    rs = (closes_i - spy60) if closes_i is not None else 0.0
    sc = confluence(rec["q"], pts, rec["vol"], None, None, None, rs)
    return nt >= 3 and sc >= 45, sc

def levels(rec, price):
    """live stop/target: the pattern's own, rejected beyond 12%; 2/4 ATR if the pattern levels are on the wrong side."""
    st, tg, a = rec["stop"], rec["target"], rec["atr"]
    if st < price < tg and abs(tg - price) >= 0.01:
        return (st, tg) if (price - st) / price <= 0.12 else None
    if not a: return None
    return price - min(2 * a, price * 0.12), price + 4 * a

def run_exit(bars, i, stop, take, atr, live=True):
    """bracket stop/target + (live=True) scale-out 33% at 1R and 2R with the stop moved up, ATR breakeven/trail updated at
    each close and used from the next session; time stop 21 sessions. Stop is checked before any target inside a bar.
    Returns (pnl %, exit index, {date: marked pnl %})."""
    n = len(bars); entry = bars[i]["c"] * (1 + SLIP / 100); risk = entry - stop
    if i + 1 >= n or risk <= 0: return None
    cur, ext, left, booked, done, path = stop, entry, 1.0, 0.0, 0, {}
    last = min(n - 1, i + HOLD)
    sell = lambda frac, px: frac * (px * (1 - SLIP / 100) / entry - 1) * 100
    lv = [entry + r * risk for r in (1.0, 2.0) if r * risk < 0.9 * (take - entry)] if live else []
    for j in range(i + 1, last + 1):
        b = bars[j]; d = b["t"][:10]
        if b["o"] <= cur or b["l"] <= cur:
            booked += sell(left, min(b["o"], cur)); path[d] = booked; return booked, j, path
        while done < len(lv) and b["h"] >= lv[done] and left > 0.34:
            booked += sell(0.33, max(lv[done], b["o"])); left -= 0.33
            cur = max(cur, entry if done == 0 else lv[done - 1]); done += 1
        if b["h"] >= take:
            booked += sell(left, max(take, b["o"])); path[d] = booked; return booked, j, path
        if live and atr:
            ext = max(ext, b["h"]); new = None
            if ext - entry >= 1.0 * atr: new = entry
            if ext - entry >= 2.0 * atr: new = max(entry, ext - 2.5 * atr)
            if new is not None and cur + 0.01 < new < b["c"] - 0.01: cur = new
        path[d] = booked + left * (b["c"] / entry - 1) * 100
    booked += sell(left, bars[last]["c"]); path[bars[last]["t"][:10]] = booked
    return booked, last, path

def build(recs, bars, states, live=True):
    """candidate pattern trades, one per (symbol, day): the best-scoring signal that passes the gates and has valid levels."""
    best = {}
    for r in recs:
        c = bars[r["sym"]]; i = r["i"]
        r60 = (c[i]["c"] / c[i - 60]["c"] - 1) * 100 if i >= 60 else None
        ok, sc = score(r, states[r["t"]], r60)
        if not ok: continue
        k = (r["sym"], r["t"])
        if k not in best or sc > best[k][0]: best[k] = (sc, r)
    out = []
    for (sym, day), (sc, r) in best.items():
        i = r["i"]; price = bars[sym][i]["c"]; lv = levels(r, price)
        if not lv: continue
        x = run_exit(bars[sym], i, lv[0], lv[1], r["atr"], live)
        if not x: continue
        mult = size_mult(sc) * 0.5
        rr = (lv[1] - price) / (price - lv[0])
        if rr < 1: mult = max(0.5, mult * rr)                 # live floor (bot._enter_signal)
        end = bars[sym][x[1]]["t"][:10]
        out.append({"sym": sym, "t": day, "t_exit": end, "pnl_pct": x[0], "R": x[0] / ((price - lv[0]) / price * 100), "path": x[2],
                    "score": sc, "w": 0.04 * mult, "p": r["p"], "i": i, "stop_pct": (price - lv[0]) / price, "take_pct": (lv[1] - price) / price,
                    "atr": r["atr"], "kind": "pat"})
    return out

def mr_prepare(T, bars):
    """add weight (10%) and a daily marked path to the mr trades; a size tilt is already inside pnl_pct."""
    idx = {s: {b["t"][:10]: k for k, b in enumerate(v)} for s, v in bars.items()}
    out = []
    for t in T:
        c = bars[t["sym"]]; i = idx[t["sym"]][t["t"]]; j = idx[t["sym"]][t["t_exit"]]
        raw_end = (c[j]["c"] / c[i]["c"] - 1) * 100
        path = {c[k]["t"][:10]: (c[k]["c"] / c[i]["c"] - 1) * 100 for k in range(i + 1, j)}
        path[t["t_exit"]] = t["pnl_pct"]
        out.append(dict(t, w=0.10, path=path, kind="mr"))
    return out

def joint(mr, pat, days, mr_counts="all", pat_cap=12, pat_per_day=2, max_pos=12, mr_per_day=4, sector_cap=2):
    """one shared book. Each session: exits, then mr entries (live runs mr first), then pattern entries by confluence.
    mr_counts: 'all' = live (every position uses slots and sector room); 'sector' = mr's sector cap counts only mr;
    'both' = mr's sector cap AND slot limit count only mr. pat_cap = most pattern positions open at once."""
    M, P = defaultdict(list), defaultdict(list)
    for t in mr: M[t["t"]].append(t)
    for t in pat: P[t["t"]].append(t)
    open_pos, taken, occ = [], [], {}
    for d in days:
        open_pos = [p for p in open_pos if p["t_exit"] > d]
        occ[d] = sum(p["kind"] == "pat" for p in open_pos)
        for kind, cands, per in (("mr", M.get(d, []), mr_per_day), ("pat", P.get(d, []), pat_per_day)):
            n = 0
            for t in sorted(cands, key=lambda x: -x.get("score", 0)):
                if n >= per: break
                own = [p for p in open_pos if p["kind"] == "mr"]
                slot_book = own if kind == "mr" and mr_counts == "both" else open_pos
                if len(slot_book) >= max_pos: break
                if kind == "pat" and sum(p["kind"] == "pat" for p in open_pos) >= pat_cap: break
                if any(p["sym"] == t["sym"] for p in open_pos): continue
                sec = market.SECTOR_OF.get(t["sym"])
                sec_book = own if kind == "mr" and mr_counts in ("sector", "both") else open_pos
                if sec and sector_cap and sum(market.SECTOR_OF.get(p["sym"]) == sec for p in sec_book) >= sector_cap: continue
                open_pos.append(t); taken.append(t); n += 1
    return taken, occ

def curve(T, days):
    """daily marked equity (start 100), weights applied to the running equity at entry."""
    ent = defaultdict(list)
    for t in T: ent[t["t"]].append(t)
    real, live, eq = 100.0, [], []
    value = 100.0
    for d in days:
        marked = 0.0; keep = []
        for t, amt, last in live:
            v = t["path"].get(d, last)
            if t["t_exit"] <= d: real += amt * v / 100
            else: marked += amt * v / 100; keep.append((t, amt, v))
        live = keep; value = real + marked; eq.append((d, value))
        live += [(t, value * t["w"], 0.0) for t in ent.get(d, [])]
    return eq

def dd(eq):
    peak, m = eq[0][1], 0.0
    for _, v in eq: peak = max(peak, v); m = max(m, (peak - v) / peak * 100)
    return round(m, 1)

def wpf(T):
    """money-weighted profit factor (weight x pnl)."""
    g = sum(t["w"] * t["pnl_pct"] for t in T if t["pnl_pct"] > 0); l = -sum(t["w"] * t["pnl_pct"] for t in T if t["pnl_pct"] <= 0)
    return round(g / l, 2) if l > 0 else None

def span(T, a, b): return [t for t in T if a <= t["t"][:4] <= b]

def ret_between(eq, a, b):
    x = [v for d, v in eq if a <= d[:4] <= b]; before = [v for d, v in eq if d[:4] < a]
    return round((x[-1] / (before[-1] if before else 100.0) - 1) * 100, 1) if x else None

def summary(T, days, cut):
    eq = curve(T, days); w = sum(t["pnl_pct"] > 0 for t in T)
    l12 = [t for t in T if t["t"] >= cut]
    return {"n": len(T), "win": round(100 * w / len(T), 1) if T else 0, "pf": wpf(T), "ret": round(eq[-1][1] - 100, 1), "dd": dd(eq),
            "l12": wpf(l12), "years": "/".join(str(wpf(span(T, y, y))) for y in ("2021", "2022", "2023", "2024", "2025", "2026")),
            "early": f"{wpf(span(T, '2021', '2023'))}/{ret_between(eq, '2021', '2023')}",
            "late": f"{wpf(span(T, '2024', '2025'))}/{ret_between(eq, '2024', '2025')}", "eq": eq}

HEAD = ("| Variant | Trades | Win % | PF | Return % | MTM DD % | L12 PF | PF 2021/22/23/24/25/26 | 21-23 PF/ret | 24-25 PF/ret |\n"
        "|---|---|---|---|---|---|---|---|---|---|")

def show(name, T, days, cut):
    s = summary(T, days, cut)
    print(f"| {name} | {s['n']} | {s['win']} | {s['pf']} | {s['ret']} | {s['dd']} | {s['l12']} | {s['years']} | {s['early']} | {s['late']} |", flush=True)
    return s

def placebo(pat_taken, bars, universe, states, draws, live=True):
    """same entry days, same stop/target distances and weights, a random watchlist stock instead of the pattern's stock."""
    idx = {s: {b["t"][:10]: k for k, b in enumerate(bars[s])} for s in universe}
    rng = random.Random(7); cache = {}; res = []
    for _ in range(draws):
        X = []
        for t in pat_taken:
            while True:
                s = rng.choice(universe); i = idx[s].get(t["t"])
                if i is not None and i + 1 < len(bars[s]) and i >= 210: break
            price = bars[s][i]["c"]; a = _atr(bars[s][i - 60:i + 1])
            x = run_exit(bars[s], i, price * (1 - t["stop_pct"]), price * (1 + t["take_pct"]), a, live)
            if x: X.append({"t": t["t"], "pnl_pct": x[0], "w": t["w"]})
        res.append((wpf(X), sum(x["pnl_pct"] for x in X) / len(X), {p: wpf(span(X, *p)) for p in (("2021", "2023"), ("2024", "2025"))}))
    return res

def main():
    bars = lab.load_bars(); rules = load_rules(); universe = [s for s in rules["swing"]["watchlist"] if len(bars.get(s, [])) >= 300]
    bt = json.load(open("data/backtest.json")); sc = json.load(open("data/scorecard.json"))
    disabled = sorted(set(bt.get("disabled", [])) | set(sc.get("disabled", []))); off = set(bt.get("disabled_sides", []))
    cache = lab.CACHE / "patternbook_recs.pkl"
    if cache.exists(): recs = pickle.load(open(cache, "rb"))
    else:
        import multiprocessing as mp
        recs = []
        with mp.Pool(2) as pool:
            for k, r in enumerate(pool.imap_unordered(collect, [(s, bars[s], disabled, off) for s in universe])):
                recs += r; print("collected", k + 1, "/", len(universe), len(recs), flush=True)
        recs.sort(key=lambda r: (r["t"], r["sym"], r["p"]))
        pickle.dump(recs, open(cache, "wb"))
    days = [b["t"][:10] for b in bars["SPY"] if b["t"][:10] >= "2021-01-01"]; last = days[-1]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    states = market_state(bars, days)
    pat = build(recs, bars, states, True); simple = build(recs, bars, states, False)
    AS, ctx = sweep.load_all()
    flat = mr_prepare(challenger.live_like(AS, ctx, tilt=False), bars); tilt = mr_prepare(challenger.stack3cap([dict(t) for t in challenger.live_like(AS, ctx, tilt=False)]), bars)
    ref = lab.portfolio(flat, **challenger.DEF_PORT)["trades"]
    key = lambda T: sorted((t["sym"], t["t"]) for t in T)
    assert key(joint(flat, [], days)[0]) == key(ref), "joint() must match lab.portfolio without a pattern book"
    print("data through", last, "| raw pattern signals", len(recs), "| candidate trades", len(pat), "| mr signals", len(flat))
    print("\n### A. Chart-pattern book on its own (live size: 4% x 0.5 x confluence mult; PF is money-weighted)"); print(HEAD)
    alone = joint([], pat, days)[0]; show("live exits", alone, days, cut)
    alone_s = joint([], simple, days)[0]; show("plain bracket + 21d time stop (sensitivity)", alone_s, days, cut)
    spy = {b["t"][:10]: b["c"] for b in bars["SPY"]}
    for name, T, live in (("live exits", alone, True), ("plain bracket", alone_s, False)):
        res = placebo(T, bars, universe, states, 100, live)
        for lab_, per, val in (("all years", None, wpf(T)), ("2021-23", ("2021", "2023"), wpf(span(T, "2021", "2023"))), ("2024-25", ("2024", "2025"), wpf(span(T, "2024", "2025")))):
            xs = sorted((r[0] if per is None else r[2][per]) for r in res)
            print(f"placebo [{name}] {lab_}: pattern PF {val} vs random-stock PF median {xs[len(xs) // 2]} [p10 {xs[len(xs) // 10]}, p90 {xs[9 * len(xs) // 10]}]; pattern beats {sum(val > x for x in xs)}%")
        print(f"placebo [{name}] mean trade %: pattern {round(sum(t['pnl_pct'] for t in T) / len(T), 3)} vs random median {round(statistics.median(r[1] for r in res), 3)}")
    names = defaultdict(int)
    for t in alone: names[t["p"]] += 1
    print("most frequent detectors:", sorted(names.items(), key=lambda x: -x[1])[:12])

    print("\n### B. How full is the pattern book when mr fires? (live shared rules, flat mr)")
    T, occ = joint(flat, pat, days)
    mrdays = {t["t"] for t in flat}
    for nm, ds in (("all sessions", days), ("sessions with an mr signal", [d for d in days if d in mrdays]), ("sessions without", [d for d in days if d not in mrdays])):
        v = sorted(occ[d] for d in ds)
        print(f"{nm}: n={len(v)} pattern positions held at the scan: mean {round(sum(v) / len(v), 1)} median {v[len(v) // 2]} p90 {v[9 * len(v) // 10]} max {v[-1]}")
    # sector room taken by pattern positions at each mr signal
    blocked = {"held by pattern book": 0, "sector full": 0, "free": 0}
    open_at = defaultdict(list)
    for d in sorted(mrdays):
        open_at[d] = [p for p in T if p["kind"] == "pat" and p["t"] < d < p["t_exit"]]
    for t in flat:
        o = open_at[t["t"]]; sec = market.SECTOR_OF.get(t["sym"])
        if any(p["sym"] == t["sym"] for p in o): blocked["held by pattern book"] += 1
        elif sec and sum(market.SECTOR_OF.get(p["sym"]) == sec for p in o) >= 2: blocked["sector full"] += 1
        else: blocked["free"] += 1
    print("mr signals (all candidates) by what the pattern book does to them:", blocked)

    for label, M in (("FLAT mr size", flat), ("LIVE TILT mr size", tilt)):
        print(f"\n### C. Joint book, {label}"); print(HEAD)
        show("mr alone (what every earlier backtest assumes)", joint(M, [], days)[0], days, cut)
        for nm, kw in (("LIVE rules: shared slots + shared sector cap", {}),
                       ("mr sector cap counts only mr", {"mr_counts": "sector"}),
                       ("mr sector cap and slots count only mr", {"mr_counts": "both"}),
                       ("shared, pattern book capped at 6", {"pat_cap": 6}),
                       ("shared, pattern book capped at 4", {"pat_cap": 4}),
                       ("shared, pattern book capped at 2", {"pat_cap": 2}),
                       ("sector-only-mr + pattern cap 6", {"mr_counts": "sector", "pat_cap": 6})):
            X = joint(M, pat, days, **kw)[0]
            s = show(nm, X, days, cut)
            m_ = [t for t in X if t["kind"] == "mr"]; p_ = [t for t in X if t["kind"] == "pat"]
            print(f"    of which mr n={len(m_)} PF={wpf(m_)} weighted P&L={round(sum(t['w'] * t['pnl_pct'] for t in m_), 1)} | pattern n={len(p_)} PF={wpf(p_)} weighted P&L={round(sum(t['w'] * t['pnl_pct'] for t in p_), 1)}")
    # monthly correlation of the two standalone books
    def monthly(eq):
        m = {}
        for d, v in eq: m[d[:7]] = v
        ks = sorted(m); return [m[b] / m[a] - 1 for a, b in zip(ks, ks[1:])]
    a, b = monthly(curve(joint(flat, [], days)[0], days)), monthly(curve(alone, days))
    print("\nmonthly return correlation, mr alone vs pattern alone:", round(statistics.correlation(a, b), 2))
    # SPY comparison for the pattern book
    inv = [sum(t["w"] for t in alone if t["t"] <= d < t["t_exit"]) for d in days]
    ex = 100.0
    for k in range(1, len(days)): ex *= 1 + inv[k - 1] * (spy[days[k]] / spy[days[k - 1]] - 1)
    print(f"pattern book average invested {round(100 * sum(inv) / len(inv), 1)}% of equity; SPY held with the same daily exposure returns {round(ex - 100, 1)}%")


def sensitivity():
    """post-hoc checks on section C: other exit model, fewer pattern entries per day, random pattern priority, mr contribution."""
    import random as R_
    bars = lab.load_bars(); rules = load_rules(); universe = [s for s in rules["swing"]["watchlist"] if len(bars.get(s, [])) >= 300]
    recs = pickle.load(open(lab.CACHE / "patternbook_recs.pkl", "rb"))
    days = [b["t"][:10] for b in bars["SPY"] if b["t"][:10] >= "2021-01-01"]; cut = (datetime.date.fromisoformat(days[-1]) - datetime.timedelta(days=365)).isoformat()
    states = market_state(bars, days); pat = build(recs, bars, states, True); simple = build(recs, bars, states, False)
    AS, ctx = sweep.load_all(); base = challenger.live_like(AS, ctx, tilt=False)
    books = (("flat", mr_prepare(base, bars)), ("tilt", mr_prepare(challenger.stack3cap([dict(t) for t in base]), bars)))
    rng = R_.Random(11); shuffled = [dict(t, score=rng.random()) for t in pat]
    for label, M in books:
        a = joint(M, [], days)[0]
        print(f"\n[{label}] mr alone weighted P&L {round(sum(t['w'] * t['pnl_pct'] for t in a), 1)}"); print(HEAD)
        for pname, P, kw0 in (("plain-bracket exits", simple, {}), ("1 pattern entry/day", pat, {"pat_per_day": 1}), ("random pattern priority", shuffled, {})):
            for nm, kw in (("live shared", {}), ("mr sector count only mr", {"mr_counts": "sector"}), ("mr sector+slots only mr", {"mr_counts": "both"}),
                           ("cap 4", {"pat_cap": 4}), ("sector-only-mr + cap 6", {"mr_counts": "sector", "pat_cap": 6}), ("cap 0", {"pat_cap": 0})):
                X = joint(M, P, days, **dict(kw0, **kw))[0]
                show(f"{pname}: {nm}", X, days, cut)
    for name, T in (("live exits", joint([], pat, days)[0],),):
        by = defaultdict(list)
        for t in T: by[t["t"][:4]].append(t["w"] * t["pnl_pct"])
        print("pattern alone weighted P&L by year:", {y: round(sum(v), 1) for y, v in sorted(by.items())})

if __name__ == "__main__":
    sensitivity() if sys.argv[1:] == ["sensitivity"] else main()
