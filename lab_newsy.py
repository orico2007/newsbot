"""Lab run 231 (2026-12-16): EARNINGS-CALENDAR (month-of-quarter) SEASONALITY (web idea). Backtest only.
Sources: https://www.nber.org/papers/w35753 (a "repetitive" month's return, Feb/May/Aug/Nov, negatively predicts the next "newsy"
month, Jan/Apr/Jul/Oct; a newsy month's return positively predicts the following repetitive month) and
https://quantpedia.com/earnings-calendar-seasonality-in-spy-which-month-of-the-quarter-to-own/ (SPY composites).
Rules fixed before the first run; month signal uses completed months only:
  paper  : hold a newsy month if the previous repetitive month was < 0; hold a repetitive month if this quarter's newsy month was > 0.
  comp1  : hold a newsy month if the previous quarter's newsy month was > 0; hold a repetitive month as in paper.
  comp4  : every newsy month, repetitive after a positive newsy month, December after a positive November.
Uses: (1) SPY / index timing sleeve vs buy and hold and a shuffled-signal null; (2) 1.25x/0.75x size tilt or skip on the champion's dips.
Long sample: S&P 500 index closes 1990-2022 bundled in the skfolio wheel (see lab_oos.py for the download). 2026 sealed.
Usage: python3 lab_newsy.py DATA_DIR"""
import csv, gzip, random, statistics, sys, os, datetime

NEWSY, REP = (1, 4, 7, 10), (2, 5, 8, 11)
COST = 0.05   # % per side whenever the position changes
RULES = ("paper", "comp1", "comp4")

def prev(y, m, k=1):
    """(year, month) k months before."""
    n = y * 12 + m - 1 - k
    return n // 12, n % 12 + 1

def held(rule, R, y, m):
    """True if the rule holds the index during month (y, m). R: (year, month) -> that month's % return; only months before (y, m) are read."""
    if m in NEWSY:
        if rule == "comp4": return True
        v = R.get(prev(y, m, 2 if rule == "paper" else 3))
        return v is not None and (v < 0 if rule == "paper" else v > 0)
    if m in REP:
        v = R.get(prev(y, m))
        return v is not None and v > 0
    if m == 12 and rule == "comp4":
        v = R.get(prev(y, m))
        return v is not None and v > 0
    return False

def monthly(pairs):
    """[(YYYY-MM-DD, close)] -> {(y, m): % return of that calendar month}; the first month is dropped."""
    last = {}
    for d, c in pairs: last[(int(d[:4]), int(d[5:7]))] = c
    ks = sorted(last)
    return {k: (last[k] / last[p] - 1) * 100 for p, k in zip(ks, ks[1:])}

def sleeve(R, months, flags):
    """compound the held months (cash earns 0), charging COST on each change of position. Returns ret %, CAGR, max DD, Sharpe."""
    eq = peak = 1.0; dd = 0.0; pos = False; rs = []
    for k, f in zip(months, flags):
        r = (R[k] if f else 0.0) - (COST if f != pos else 0.0); pos = f
        eq *= 1 + r / 100; peak = max(peak, eq); dd = max(dd, 1 - eq / peak); rs.append(r)
    sd = statistics.pstdev(rs)
    return {"ret": (eq - 1) * 100, "cagr": (eq ** (12 / len(rs)) - 1) * 100, "mdd": dd * 100,
            "sharpe": statistics.mean(rs) / sd * 12 ** 0.5 if sd else 0.0}

def edge(R, months, flags):
    """mean return of held newsy/repetitive months minus mean of the not-held ones."""
    a = [R[k] for k, f in zip(months, flags) if f and k[1] in NEWSY + REP]
    b = [R[k] for k, f in zip(months, flags) if not f and k[1] in NEWSY + REP]
    return (statistics.mean(a) - statistics.mean(b)) if a and b else 0.0

def shuffle_p(R, months, flags, n=4000, seed=1):
    """share of shuffles (flags permuted within the same calendar month) whose edge is at least the real one."""
    rng = random.Random(seed); real = edge(R, months, flags); hit = 0
    by = {m: [i for i, k in enumerate(months) if k[1] == m] for m in range(1, 13)}
    for _ in range(n):
        g = list(flags)
        for ix in by.values():
            v = [flags[i] for i in ix]; rng.shuffle(v)
            for i, x in zip(ix, v): g[i] = x
        hit += edge(R, months, g) >= real
    return hit / n

def stage1(label, R, lo, hi):
    ms = sorted(k for k in R if lo <= k[0] <= hi)
    bh = sleeve(R, ms, [True] * len(ms))
    print(f"{label} {lo}-{hi}: buy&hold CAGR {bh['cagr']:.2f} mdd {bh['mdd']:.1f} sharpe {bh['sharpe']:.2f}")
    for rule in RULES:
        fl = [held(rule, R, *k) for k in ms]; s = sleeve(R, ms, fl)
        print(f"   {rule:6} invested {sum(fl) / len(fl):4.0%} CAGR {s['cagr']:5.2f} mdd {s['mdd']:5.1f} sharpe {s['sharpe']:.2f} "
              f"| held-minus-skipped {edge(R, ms, fl):+.2f}%/month p={shuffle_p(R, ms, fl):.3f}")

def main(data):
    with gzip.open(os.path.join(data, "sp500_index.csv.gz"), "rt", encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    IDX = monthly([(r[0], float(r[1])) for r in rows])
    import lab, sweep, challenger, portfolio_test as PT
    from lab_52wh import row
    from lab_retrace import tilt
    bars = lab.load_bars(); spy = bars["SPY"]
    SPY = monthly([(b["t"][:10], b["c"]) for b in spy])
    for lo, hi in ((1991, 1999), (2000, 2009), (2010, 2018), (1991, 2018)): stage1("index", IDX, lo, hi)
    for lo, hi in ((2019, 2022), (2023, 2025), (2019, 2025)): stage1("SPY  ", SPY, lo, hi)
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    cut = (datetime.date.fromisoformat(spy[-1]["t"][:10]) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    flat = challenger.live_like(AS, ctx, tilt=False); T = challenger.live_like(AS, ctx)
    row("CHAMPION (tilted)", T, kw, cut)
    for rule in ("paper", "comp1"):
        fav = lambda t: held(rule, SPY, int(t["t"][:4]), int(t["t"][5:7]))
        row(f"  bucket {rule} favourable months", [t for t in T if fav(t)], kw, cut)
        row(f"  bucket {rule} other months", [t for t in T if not fav(t)], kw, cut)
        TT = tilt(flat, T, fav)
        row(f"TILT 1.25/0.75 {rule}", TT, kw, cut)
        for en, lo, hi in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            row(f"  champion {en}", [t for t in T if lo <= t["t"][:4] <= hi], kw, cut)
            row(f"  tilt {rule} {en}", [t for t in TT if lo <= t["t"][:4] <= hi], kw, cut)

if __name__ == "__main__":
    main(sys.argv[1])
