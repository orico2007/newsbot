"""Lab run 246: buy a new ALL-TIME HIGH, leave on a very wide ATR trailing stop, no time limit (web idea: Wilcox & Crittenden;
Zarattini, Pagani & Wilcox 2025). Runs 75 and the 52-week-high runs used short holds or N-day-low exits; this had not been run.
Backtest only.
  A) 498 S&P 500 stocks (survivors), daily adjusted CLOSES, signals 1990-2015; history from 1962, so the high is a true all-time
     high for the symbol's listed history. Early 1990-2004, confirm 2005-2015.
  B) the price cache, 2021-2025 (2026 sealed). The cache starts late 2018, so "all-time high" there is only a multi-year high.
    python3 lab_ath.py DATA      (DATA = folder with SP500*.rda, see lab_oos_sp500.py)"""
import datetime, random, statistics, sys
from collections import defaultdict
import market, lab_sizestress as Z
import lab_oos as O, lab_oos_sp500 as S

# all fixed before the first run
VARIANTS = (("V1 stop 10 ATR (primary)", 10, False), ("V2 stop 5 ATR", 5, False), ("V3 stop 10 ATR, SPY>200d entry", 10, True))
ATR_N, SLIP, MIN_PX, MIN_HIST, MOM, DRAWS, SEED = 42, 0.05, 5.0, 252, 126, 100, 246

def atr(c, k, n=ATR_N):
    """K x Wilder mean of |close change| (close-only stand-in for ATR)."""
    return O.atr_proxy(c, k, n)

def exit_of(c, a, i, mult):
    """(exit index, stopped) for a buy at close i: the stop is the highest close since entry minus mult ATR, never lowered;
    sold at the first close below it, else still open at the last close."""
    peak, stop = c[i], c[i] - mult * a[i]
    for j in range(i + 1, len(c)):
        if c[j] < stop: return j, True
        peak = max(peak, c[j]); stop = max(stop, peak - mult * a[j])
    return len(c) - 1, False

def is_ath(c, min_hist=MIN_HIST):
    """flag per day: close above every earlier close of the series."""
    out, hi = [], float("-inf")
    for i, v in enumerate(c):
        out.append(i >= min_hist and v >= hi); hi = max(hi, v)
    return out

def trade(sym, A, i, mult):
    c = A["c"]
    if i >= len(c) - 1 or not A["atr"][i]: return None
    j, _ = exit_of(c, A["atr"], i, mult)
    entry = c[i] * (1 + SLIP / 100)
    return {"sym": sym, "t": A["t"][i], "t_exit": A["t"][j], "px": c[i], "held": j - i,
            "pnl_pct": (c[j] * (1 - SLIP / 100) / entry - 1) * 100, "score": c[i] / c[i - MOM] - 1}

def candidates(AS, mult, start, end):
    """ATH trades, and per day the (sym, i) pool of every tradable stock (for the random-stock placebo)."""
    T, pool = [], defaultdict(list)
    for sym, A in AS.items():
        c, flag = A["c"], A["ath"]
        for i in range(max(MOM, A["min_i"]), len(c) - 1):
            d = A["t"][i]
            if not start <= d[:4] <= end or c[i] < MIN_PX or not A["atr"][i]: continue
            pool[d].append((sym, i))
            if flag[i]: T.append(trade(sym, A, i, mult))
    return T, pool

def placebo(AS, T, pool, mult, rng):
    """same number of candidates each day, random stocks, random priority, same exit."""
    n = defaultdict(int)
    for t in T: n[t["t"]] += 1
    out = []
    for d, k in n.items():
        for sym, i in rng.sample(pool[d], min(k, len(pool[d]))):
            t = trade(sym, AS[sym], i, mult); t["score"] = rng.random(); out.append(t)
    return out

def run(T, price, cal):
    R = Z.simulate(T, price, cal, 10); s = Z.stats(R); s["R"] = R
    s["held"] = statistics.mean(t["held"] for t in R["taken"]) if R["taken"] else 0
    s["years"] = Z.by_year(R)
    return s

def line(name, s):
    print(f"  {name:32} n={s['n']:5} win={s['win']:4.1f} PF={s['pf']:5} CAGR={s['cagr']:5.1f} mtmDD={s['mdd']:5.1f} C/DD={s['ratio']:4.2f} "
          f"inv={s['inv']:4.1f} held={s['held']:5.0f}", flush=True)

def years_line(s): print("      " + "  ".join(f"{y[2:]}:{r}/{p}" for y, (r, p) in s["years"].items()))

def curve_stats(days, v):
    cagr = ((v[-1] / v[0]) ** (252 / len(days)) - 1) * 100; dd = Z.max_dd(v)
    return f"CAGR={cagr:5.1f} mtmDD={dd:5.1f} C/DD={cagr / dd if dd else 0:4.2f}"

def rets(v): return [v[i] / v[i - 1] - 1 for i in range(1, len(v))]

def blend(base, extra, w):
    """one account: base daily return plus w times the other book's (rebalanced daily)."""
    out = [100.0]
    for a, b in zip(rets(base), rets(extra)): out.append(out[-1] * (1 + a + w * b))
    return out

def monthly(days, v):
    end = {}
    for d, x in zip(days, v[1:]): end[d[:7]] = x
    out, prev = [], v[0]
    for m in sorted(end): out.append(end[m] / prev - 1); prev = end[m]
    return out

def prepare(AS, k):
    for A in AS.values():
        A["atr"] = atr(A["c"], k); A["ath"] = is_ath(A["c"])
    return {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}

def long_part(data, k):
    closes, sectors, idates, ic = S.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: {"t": d, "c": c, "min_i": MIN_HIST} for s, (d, c) in closes.items() if len(c) > MIN_HIST + 20}
    price = prepare(AS, k); gate = O.gate_map(idates, ic); ix = dict(zip(idates, ic))
    for name, a, b in (("early 1990-2004", "1990", "2004"), ("confirm 2005-2015", "2005", "2015")):
        cal = [d for d in idates if a <= d[:4] <= b]
        print(f"\nA) {len(AS)} S&P 500 stocks, {name} (positions still open at the end are valued there)")
        print("  S&P 500 index buy and hold (no dividends): " + curve_stats(cal, [ix[d] for d in cal]))
        cache = {}
        for label, mult, gated in VARIANTS:
            if mult not in cache: cache[mult] = candidates(AS, mult, a, b)
            T, pool = cache[mult]
            # exits past the window end are cut at its last close
            last = cal[-1]
            def cut(t):
                if t["t_exit"] <= last: return t
                px = price[t["sym"]]
                d = next((x for x in reversed(cal) if x in px), None)
                return dict(t, t_exit=last, pnl_pct=(px[d] * (1 - SLIP / 100) / (t["px"] * (1 + SLIP / 100)) - 1) * 100)
            T = [cut(t) for t in T if not gated or gate.get(t["t"], False)]
            s = run(T, price, cal); line(label, s); years_line(s)
            rng = random.Random(SEED); P = []
            for _ in range(DRAWS if mult == 10 and not gated else DRAWS // 4):
                P.append(run([cut(t) for t in placebo(AS, T, pool, mult, rng)], price, cal))
            for key in ("pf", "cagr", "ratio"):
                v = sorted(p[key] for p in P)
                print(f"      random stocks, {key:5}: median {v[len(v) // 2]:.2f}; ATH beats {100 * sum(x < s[key] for x in v) / len(v):.0f}% of {len(v)}")

def cache_part(k):
    import challenger, sweep, lab
    AS, ctx = sweep.load_all()
    base = challenger.live_like(AS, ctx, tilt=False); tilted = challenger.stack3cap(base)
    price = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    champ = [dict(b, px=price[b["sym"]][b["t"]], m=min(1.5, max(0.5, u["pnl_pct"] / b["pnl_pct"])) if b["pnl_pct"] else 1.0)
             for b, u in zip(base, tilted) if "2021" <= b["t"][:4] <= "2025"]
    cal = [d for d in AS["AAPL"]["t"] if "2021" <= d[:4] <= "2025"]
    X = {s: {"t": A["t"], "c": A["c"], "min_i": MIN_HIST} for s, A in AS.items()}
    prepare(X, k)
    spy = {b["t"]: b["c"] for b in lab.load_bars()["SPY"]}; spyv = [100 * spy[d] / spy[cal[0]] for d in cal]
    spyv = [100.0] + spyv
    C = run(champ, price, cal)
    cut_day = (datetime.date.fromisoformat(cal[-1][:10]) - datetime.timedelta(days=365)).isoformat()
    print(f"\nB) price cache, {cal[0][:10]} to {cal[-1][:10]} (2026 sealed), {len(X)} stocks")
    line("champion (tilted)", C); years_line(C)
    print("  SPY buy and hold: " + curve_stats(cal, spyv))
    books = []
    for label, mult, gated in VARIANTS:
        T, pool = candidates(X, mult, "2021", "2025")
        last = cal[-1]
        def cut(t):
            if t["t_exit"] <= last: return t
            return dict(t, t_exit=last, pnl_pct=(price[t["sym"]][last] * (1 - SLIP / 100) / (t["px"] * (1 + SLIP / 100)) - 1) * 100)
        T = [cut(t) for t in T if not gated or ctx["a200"].get(t["t"], False)]
        s = run(T, price, cal); books.append((label, s)); line(label, s); years_line(s)
        rng = random.Random(SEED)
        P = [run([cut(t) for t in placebo(X, T, pool, mult, rng)], price, cal) for _ in range(DRAWS)]
        for key in ("pf", "cagr", "ratio"):
            v = sorted(p[key] for p in P)
            print(f"      random stocks, {key:5}: median {v[len(v) // 2]:.2f}; ATH beats {100 * sum(x < s[key] for x in v) / len(v):.0f}% of {len(v)}")
    print("\n  one account: champion + 0.5 x another book")
    cm = monthly(cal, C["R"]["curve"])
    for label, v in [("champion alone", None), ("+ 0.5 SPY", spyv)] + [("+ 0.5 " + n, s["R"]["curve"]) for n, s in books]:
        b = C["R"]["curve"] if v is None else blend(C["R"]["curve"], v, 0.5)
        i0 = next(i for i, d in enumerate(cal) if d[:10] >= cut_day)
        corr = "" if v is None else f" corr with champion={statistics.correlation(cm, monthly(cal, v)):.2f}"
        ys = []
        prev = b[0]
        for y in ("2021", "2022", "2023", "2024", "2025"):
            end = b[max(i for i, d in enumerate(cal) if d[:4] == y) + 1]; ys.append(f"{(end / prev - 1) * 100:.1f}"); prev = end
        print(f"  {label:42} {curve_stats(cal, b)} last12m={(b[-1] / b[i0] - 1) * 100:5.1f}% years {'/'.join(ys)}{corr}")

if __name__ == "__main__":
    import lab
    k, _, _ = O.calibrate()
    saved = dict(market.SECTOR_OF)
    long_part(sys.argv[1], k)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(saved)
    cache_part(k)
