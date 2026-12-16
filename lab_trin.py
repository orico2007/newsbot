"""Lab run 233 (2026-12-16): ARMS INDEX (TRIN) built from the universe's single stocks (web idea). Backtest only.
Sources: https://quantifiedstrategies.substack.com/p/trin-arms-index-trading-strategy (buy SPY at the close when TRIN is high,
exit when the close is above the previous day's high; no figures published, page not used as evidence) and
https://quantifiedstrategies.substack.com/p/trin-arms-index-trading-strategy-a94 (definition; rules paywalled).
TRIN = (advancers / decliners) / (advancing volume / declining volume), close vs previous close, share volume, ETFs excluded.
Above 1 = volume concentrated in the decliners.
Rules fixed before the first run (2026 sealed for every choice):
  champion conditioner: features = signal-day TRIN and its 10-day mean; skip rules = lowest/highest third, lowest/highest half
  of each (8); pick on 2021-23 PF, confirm 2024-25, then the pick as a 1.25x/0.75x tilt clipped with the live tilt.
  SPY sleeve: buy the close if TRIN > 1, > 1.5 or > 2 (3), exit at the first close above the previous high, max 10 sessions,
  0.05% per side; compared with entering on ANY day under the same exit. Choose on 2020-23 (single-stock history starts 2020-07), confirm 2024-25.
Usage: python3 lab_trin.py"""
import datetime, statistics
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

ETFS = {"SPY", "QQQ", "IWM", "DIA", "SMH", "XBI", "ITA", "VIXY", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP",
        "XLRE", "XLU", "XLV", "XLY"}
COST = 0.05

def trin(moves):
    """moves: (price change, volume) per stock for one day. None if any side is empty."""
    up = [v for d, v in moves if d > 0]; dn = [v for d, v in moves if d < 0]
    if not up or not dn or sum(up) <= 0 or sum(dn) <= 0: return None
    return (len(up) / len(dn)) / (sum(up) / sum(dn))

def series(bars, min_n=50):
    day = {}
    for s, B in bars.items():
        if s in ETFS: continue
        for a, b in zip(B, B[1:]):
            day.setdefault(b["t"][:10], []).append((b["c"] - a["c"], b["v"]))
    out = {d: trin(m) for d, m in sorted(day.items()) if len(m) >= min_n}
    return {d: v for d, v in out.items() if v is not None}

def mean_n(S, n=10):
    k = list(S)
    return {k[i]: sum(S[k[j]] for j in range(i - n + 1, i + 1)) / n for i in range(n - 1, len(k))}

def sleeve(spy, flag, hold=10):
    """Non-overlapping SPY trades (entry date, % net of costs, bars held): enter at close i if flag(date)."""
    out, i, n = [], 1, len(spy)
    while i < n - 1:
        if not flag(spy[i]["t"][:10]): i += 1; continue
        j = i + 1
        while j < n - 1 and spy[j]["c"] <= spy[j - 1]["h"] and j - i < hold: j += 1
        out.append((spy[i]["t"][:10], (spy[j]["c"] / spy[i]["c"] - 1) * 100 - 2 * COST, j - i))
        i = j
    return out

def stats(T, lo, hi):
    t = [x for x in T if lo <= x[0][:4] <= hi]
    if not t: return "n=0"
    w = sum(p for _, p, _ in t if p > 0); l = -sum(p for _, p, _ in t if p < 0)
    return (f"n={len(t):3} win={100 * sum(p > 0 for _, p, _ in t) / len(t):4.1f} PF={w / l if l else 99:5.2f} "
            f"avg={statistics.mean(p for _, p, _ in t):+.3f}% per bar={sum(p for _, p, _ in t) / sum(b for _, _, b in t):+.3f}%")

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); bars = lab.load_bars(); spy = bars["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    S = series(bars); S10 = mean_n(S)
    print("TRIN days", len(S), min(S), max(S), "median %.2f" % statistics.median(S.values()))
    print("-- SPY sleeve (close entry, exit close > prior high, max 10) --")
    for nm, f in (("any day", lambda d: d in S), ("TRIN>1", lambda d: S.get(d, 0) > 1), ("TRIN>1.5", lambda d: S.get(d, 0) > 1.5),
                  ("TRIN>2", lambda d: S.get(d, 0) > 2)):
        T = sleeve(spy, f)
        for lo, hi in (("2020", "2023"), ("2024", "2025")):
            print(f"{nm:10} {lo}-{hi}: {stats(T, lo, hi)}")
        print(f"{nm:10} per year:", {y: round(sum(p for d, p, _ in T if d[:4] == y), 1) for y in map(str, range(2020, 2026))})

    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    F, T = [], []
    for f, t in zip(flat, tl):
        d = t["t"][:10]
        if d not in S or d not in S10: continue
        F.append(f); T.append(dict(t, _d=S[d], _m=S10[d]))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES, E = {}, {}
    for key, label in (("_d", "day"), ("_m", "10d")):
        a = sorted(t[key] for t in T); a1, a2 = a[len(a) // 3], a[2 * len(a) // 3]; med = a[len(a) // 2]
        print(f"{label} TRIN terciles {a1:.3f}/{a2:.3f} median {med:.3f}")
        for nm, k in (("low third", lambda t: t[key] <= a1), ("mid", lambda t: a1 < t[key] <= a2),
                      ("high third", lambda t: t[key] > a2)):
            row(f"  bucket {label} {nm}", [t for t in T if k(t)], kw, cut)
        for nm, k in (("skip low third", lambda t, key=key, x=a1: t[key] > x), ("skip high third", lambda t, key=key, x=a2: t[key] <= x),
                      ("skip low half", lambda t, key=key, x=med: t[key] > x), ("skip high half", lambda t, key=key, x=med: t[key] <= x)):
            RULES[f"{label} {nm}"] = k
    for nm, k in RULES.items():
        E[nm] = row("early " + nm, [t for t in T if early(t) and k(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and k(t)], kw, cut)
        row("full  " + nm, [t for t in T if k(t)], kw, cut)
    pick = max(E, key=E.get); k = RULES[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, k)
    row("TILT 1.25/0.75 on early pick (clipped with live tilt)", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 8 skip rules + 1 tilt + 3 sleeve thresholds = 12 (run233)")
