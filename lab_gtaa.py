"""Lab run 130 (2026-12-03): slow monthly cross-asset trend / momentum rotation as a second sleeve (web idea:
Faber GTAA, Antonacci dual momentum, Keller VAA, SPY-TLT paired switching). Backtest only. 2026 is sealed (data cut).
Needs bars_cache/bars.json.gz and bars_cache/cross.json.gz. Bars are split-adjusted PRICE only: no dividends/coupons,
which understates bond ETFs. Cash earns 0 (same as the champion's idle cash)."""
import statistics
import lab, sweep, challenger

END, START = "2026", "2021-07-30"          # first month-end with 12 months of cross-asset history
SLIP = 0.05                                 # % per side on traded value
GTAA = ["SPY", "IWM", "IEF", "GLD", "HYG"]  # proxy for Faber's 5 (no foreign stocks / REITs / commodities in the cache)

def load():
    b, x = lab.load_bars(), lab.load_bars("bars_cache/cross.json.gz")
    days = [r["t"][:10] for r in b["SPY"] if x["GLD"][0]["t"][:10] <= r["t"][:10] < END]
    P = {}
    for s in ["SPY", "QQQ", "IWM"] + list(x):
        m = {r["t"][:10]: r["c"] for r in (x.get(s) or b[s])}; last = None; col = []
        for d in days:
            last = m.get(d, last); col.append(last)
        P[s] = col
    return days, P

def rebalance_days(days, offset=0):
    """indexes of the last trading day of each month, shifted `offset` sessions later; the data's last day is not a month end."""
    return [i + offset for i in range(len(days) - 1) if days[i][:7] != days[i + 1][:7] and i + offset < len(days)]

def month_closes(days, P, s, i):
    """closes at previous month ends plus the decision day i (newest last)."""
    return [P[s][j] for j in rebalance_days(days) if j < i - 17] + [P[s][i]]

def ret(mc, k): return mc[-1] / mc[-1 - k] - 1

def above_sma(mc, n=10): return mc[-1] > sum(mc[-n:]) / n

def mom13612(mc): return (12 * ret(mc, 1) + 4 * ret(mc, 3) + 2 * ret(mc, 6) + ret(mc, 12)) / 4

# ---- rules: month-end closes -> target weights (rest is cash)
def trend_rule(assets, n=10):
    return lambda m: {s: 1 / len(assets) for s in assets if above_sma(m(s), n)}

def static_rule(assets):
    return lambda m: {s: 1 / len(assets) for s in assets}

def gem(m):
    best = max(("SPY", "IWM"), key=lambda s: ret(m(s), 12))
    return {best: 1.0} if ret(m(best), 12) > ret(m("SHY"), 12) else {"IEF": 1.0}

def vaa(m):
    off = ["SPY", "QQQ", "IWM", "HYG"]
    if all(mom13612(m(s)) > 0 for s in off): return {max(off, key=lambda s: mom13612(m(s))): 1.0}
    return {max(("SHY", "IEF", "LQD"), key=lambda s: mom13612(m(s))): 1.0}

def top3(assets, look=6):
    def f(m):
        best = sorted(assets, key=lambda s: -ret(m(s), look))[:3]
        return {s: 1 / 3 for s in best if ret(m(s), look) > 0}
    return f

def paired(m): return {max(("SPY", "TLT"), key=lambda s: ret(m(s), 3)): 1.0}

def run(days, P, rule, offset=0, slip=SLIP, start=START):
    """daily portfolio returns from `start`; trades at the decision day's close, weights drift in between."""
    reb = set(rebalance_days(days, offset)); i0 = next(i for i, d in enumerate(days) if d >= start)
    i0 = min(i for i in reb if i >= i0)
    w, out, turn, hist = {}, {}, 0.0, []
    for i in range(i0, len(days)):
        r = 0.0
        if i > i0:
            moves = {s: P[s][i] / P[s][i - 1] - 1 for s in w}
            r = sum(w[s] * moves[s] for s in w)
            w = {s: w[s] * (1 + moves[s]) / (1 + r) for s in w}
        if i in reb:
            new = rule(lambda s: month_closes(days, P, s, i))
            t = sum(abs(new.get(s, 0) - w.get(s, 0)) for s in set(new) | set(w))
            r -= t * slip / 100; turn += t; w = new; hist.append((days[i], dict(new)))
        out[days[i]] = r
    return out, turn, hist

def stats(rets, lo="0", hi="9999"):
    ds = [d for d in sorted(rets) if lo <= d[:4] <= hi]
    if not ds: return {}
    eq, peak, mdd, months = 1.0, 1.0, 0.0, {}
    for d in ds:
        eq *= 1 + rets[d]; peak = max(peak, eq); mdd = max(mdd, 1 - eq / peak)
        months[d[:7]] = months.get(d[:7], 1.0) * (1 + rets[d])
    m = [v - 1 for v in months.values()]
    loss = -sum(x for x in m if x < 0)
    sd = statistics.pstdev([rets[d] for d in ds])
    return {"ret": 100 * (eq - 1), "cagr": 100 * (eq ** (252 / len(ds)) - 1), "mdd": 100 * mdd,
            "sharpe": statistics.mean(rets[d] for d in ds) / sd * 252 ** .5 if sd else 0,
            "mpf": sum(x for x in m if x > 0) / loss if loss else 99.0}

def show(name, rets, turn=None):
    a = stats(rets); e, l = stats(rets, "2021", "2023"), stats(rets, "2024", "2025")
    ys = " ".join(f"{y}:{stats(rets, y, y)['ret']:.1f}/{stats(rets, y, y)['mpf']:.2f}" for y in sorted({d[:4] for d in rets}))
    t = "" if turn is None else f" turn/yr={turn / (len(rets) / 252):.1f}x"
    print(f"{name:34} ret={a['ret']:6.1f} cagr={a['cagr']:5.1f} mdd={a['mdd']:5.1f} sh={a['sharpe']:5.2f} mPF={a['mpf']:5.2f} | "
          f"21-23 {e['ret']:5.1f}/{e['sharpe']:5.2f} 24-25 {l['ret']:5.1f}/{l['sharpe']:5.2f}{t}\n{'':34} year ret/mPF {ys}")

# ---- champion, marked to market daily
def champion_daily(days):
    """daily return and invested fraction of the champion book (10% x 12, 4/day), open trades marked at the close."""
    import portfolio_test as PT
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    tilted = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    mult = {(t["sym"], t["t"]): (t["pnl_pct"] / f["pnl_pct"] if f["pnl_pct"] else 1.0) for t, f in zip(tilted, flat)}
    taken = lab.portfolio([t for t in tilted if t["t"] < END], **challenger.DEF_PORT)["trades"]
    ret_, inv = {d: 0.0 for d in days}, {d: 0.0 for d in days}
    for t in taken:
        A = AS[t["sym"]]; i = A["t"].index(t["t"]); m = mult[(t["sym"], t["t"])]; entry = A["c"][i] * (1 + sweep.SLIP / 100); prev = 0.0
        for k in range(i + 1, i + t["held"] + 1):
            d = A["t"][k][:10]
            cur = t["pnl_pct"] if k == i + t["held"] else m * (A["c"][k] / entry - 1) * 100
            if d in ret_:
                ret_[d] += 0.10 * (cur - prev) / 100
                inv[d] += 0.10          # held over the night before day d
            prev = cur
    return ret_, inv, taken

def combine(champ, inv, sleeve, share):
    """sleeve gets `share` of equity, but never more than the cash the champion left free."""
    return {d: champ[d] + min(share, max(0.0, 1 - inv[d])) * sleeve[d] for d in sleeve}

VARIANTS = [
    ("PRIMARY GTAA-5 proxy, 10m SMA", trend_rule(GTAA)),
    ("GTAA 7 (+TLT, UUP), 10m SMA", trend_rule(GTAA + ["TLT", "UUP"])),
    ("dual momentum SPY/IWM else IEF", gem),
    ("VAA-G4 proxy T1/B1", vaa),
    ("top3 6m of 6 assets, >0", top3(["SPY", "QQQ", "IWM", "GLD", "TLT", "UUP"])),
    ("paired switching SPY/TLT 3m", paired),
]

if __name__ == "__main__":
    days, P = load()
    print("data", days[0], days[-1], "| start", START, "| variants", len(VARIANTS))
    print("\n== sleeves alone")
    R = {}
    for nm, rule in VARIANTS:
        R[nm], turn, hist = run(days, P, rule); show(nm, R[nm], turn)
    print("\n== benchmarks (no timing)")
    for nm, a in (("static equal weight GTAA-5", GTAA), ("static equal weight 7", GTAA + ["TLT", "UUP"]), ("SPY buy and hold", ["SPY"]), ("GLD buy and hold", ["GLD"])):
        r, turn, _ = run(days, P, static_rule(a)); show(nm, r, turn)
    prim = VARIANTS[0][1]
    print("\n== robustness of the primary")
    for s in GTAA:
        a = [x for x in GTAA if x != s]
        show(f"drop {s}", run(days, P, trend_rule(a))[0]); show(f"  static without {s}", run(days, P, static_rule(a))[0])
    for n in (6, 8, 12): show(f"SMA {n} months", run(days, P, trend_rule(GTAA, n))[0])
    print("rebalance-day offset (sessions after month end): ret / sharpe / mdd")
    for nm, rule in VARIANTS:
        row = [stats(run(days, P, rule, offset=o)[0]) for o in (0, 4, 8, 12, 16)]
        print(f"  {nm:34}", "  ".join(f"{s['ret']:.0f}/{s['sharpe']:.2f}/{s['mdd']:.0f}" for s in row))
    for sl in (0.0, 0.15): show(f"primary slip {sl}", run(days, P, prim, slip=sl)[0])

    print("\n== with the champion (marked to market daily)")
    cr, inv, taken = champion_daily(days)
    cr = {d: cr[d] for d in R[VARIANTS[0][0]]}
    print("champion trades", len(taken), "| mean invested", round(100 * statistics.mean(inv[d] for d in cr), 1), "% | max", round(100 * max(inv.values())))
    show("champion alone", cr)
    mon = lambda r: [sum(v for d, v in r.items() if d[:7] == m) for m in sorted({d[:7] for d in r})]
    for nm, _ in VARIANTS:
        for share in (0.3, 0.6):
            show(f"+ {share:.0%} {nm}"[:34], combine(cr, inv, R[nm], share))
        print(f"{'':34} monthly corr with champion {statistics.correlation(mon(cr), mon(R[nm])):.2f}")
    st = run(days, P, static_rule(GTAA))[0]
    for share in (0.3, 0.6): show(f"+ {share:.0%} static GTAA-5", combine(cr, inv, st, share))

# ---- follow-up checks on the best variant (top3), chosen AFTER seeing the six rows: discount it
SIX = ["SPY", "QQQ", "IWM", "GLD", "TLT", "UUP"]

def topn(assets, n=3, look=6, score=None):
    def f(m):
        sc = {s: (score(m(s)) if score else ret(m(s), look)) for s in assets}
        return {s: 1 / n for s in sorted(assets, key=lambda s: -sc[s])[:n] if sc[s] > 0}
    return f

def checks(draws=2000, seed=7):
    import random
    days, P = load()
    short = lambda nm, r: (lambda a, e, l: print(f"  {nm:34} ret={a['ret']:6.1f} mdd={a['mdd']:5.1f} sh={a['sharpe']:5.2f} | 21-23 {e['ret']:5.1f} 24-25 {l['ret']:5.1f}"))(
        stats(r), stats(r, "2021", "2023"), stats(r, "2024", "2025"))
    print("lookback / count")
    for look in (1, 3, 6, 9, 12): short(f"top3 {look}m", run(days, P, topn(SIX, 3, look))[0])
    for n in (1, 2, 4): short(f"top{n} 6m", run(days, P, topn(SIX, n))[0])
    short("top3 13612W", run(days, P, topn(SIX, 3, score=mom13612))[0])
    print("without gold")
    five = [s for s in SIX if s != "GLD"]
    short("top3 6m without GLD", run(days, P, topn(five))[0]); short("static without GLD", run(days, P, static_rule(five))[0])
    short("static equal weight of the 6", run(days, P, static_rule(SIX))[0])
    for drop in ("SPY", "QQQ", "IWM", "TLT", "UUP"): short(f"top3 6m without {drop}", run(days, P, topn([s for s in SIX if s != drop]))[0])
    # placebo: same number of assets held each month as the real rule, chosen at random
    for assets, label in ((SIX, "with GLD"), (five, "without GLD")):
        real, _, hist = run(days, P, topn(assets))
        counts = [len(w) for _, w in hist]; rng = random.Random(seed); null = []
        for _ in range(draws):
            it = iter(counts)
            null.append(run(days, P, lambda m: {s: 1 / 3 for s in rng.sample(assets, next(it))})[0])
        for lbl, a, b in (("all", "0", "9"), ("21-23", "2021", "2023"), ("24-25", "2024", "2025")):
            x = stats(real, a, b); ns = [stats(n, a, b) for n in null]
            print(f"  placebo {label} {lbl}: ret {x['ret']:.1f} beats {100 * sum(n['ret'] < x['ret'] for n in ns) / draws:.0f}% (median {statistics.median(n['ret'] for n in ns):.1f}); "
                  f"sharpe beats {100 * sum(n['sharpe'] < x['sharpe'] for n in ns) / draws:.0f}%")
