"""Lab run 129 (2026-12-03): WHERE to take the exit. Resting sell limit at the prior day's high (fills intraday) vs the live
exit (sell at the close once close > prior high), plus first-profitable-close, first-up-close and scale-out exits. Own idea.
Same live-like entries and size tilt for every row; only the exit changes. 2026 sealed. Backtest only."""
import random, collections
import lab, sweep, challenger, research
import portfolio_test as PT
from sweep import SLIP
from lab_breadth import breadth_series
from lab_sector import feats
import lab_filteraudit as FA

def sim(A, i, mode="ref", stop_k=4.0, hold=7, off=0.0, through=0.0, run_hold=10):
    """One long trade bought at the close of bar i. mode: ref | limit | first_profit | first_up.
    limit: from i+1 a sell limit rests at high[j-1] + off*ATR(signal day); a gap above it fills at the open; otherwise it fills
    at the limit when high[j] >= limit*(1+through). The stop is checked first, so a bar that touches both counts as a stop."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; n = len(c); atr = A["atr"][i]
    if not atr: return None
    entry = c[i] * (1 + SLIP / 100); stop = entry - stop_k * atr
    last = min(n - 1, i + hold)
    if last <= i: return None
    px, jx = None, last
    for j in range(i + 1, last + 1):
        if o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if mode == "limit":
            lim = h[j - 1] + off * atr
            if o[j] >= lim: px, jx = o[j], j; break
            if h[j] >= lim * (1 + through): px, jx = lim, j; break
        elif ((mode == "ref" and c[j] > h[j - 1]) or (mode == "first_profit" and c[j] > entry)
              or (mode == "first_up" and c[j] > c[j - 1])): px, jx = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "te": A["t"][jx], "jx": jx, "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": jx - i}

def scaled(A, i, runner="trail", stop_k=4.0, hold=7, run_hold=10):
    """Half leaves at the live exit, the other half stays: until a close below the previous day's low (trail) or until
    run_hold days; same 4 ATR stop. A trade that reached the 7-day time stop (no live exit signal) leaves whole."""
    first = sim(A, i, "ref", stop_k, hold)
    if not first: return None
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; n = len(c); j0 = first["jx"]
    if not (j0 > i and c[j0] > h[j0 - 1]): return first
    entry = c[i] * (1 + SLIP / 100); atr = A["atr"][i]; stop = entry - stop_k * atr; last = min(n - 1, i + run_hold)
    px, jx = c[last] if last > j0 else c[j0], max(last, j0)
    for j in range(j0 + 1, last + 1):
        if o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if runner == "trail" and c[j] < l[j - 1]: px, jx = c[j], j; break
    second = (px * (1 - SLIP / 100) - entry) / entry * 100
    pnl = (first["pnl_pct"] + second) / 2
    return {"t": A["t"][i], "te": A["t"][jx], "jx": jx, "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": jx - i}

def mixed(A, i):
    """half on the resting limit, half on the live exit."""
    a, b = sim(A, i, "limit"), sim(A, i, "ref")
    if not a or not b: return None
    later = max(a, b, key=lambda r: r["jx"])
    return dict(later, pnl_pct=(a["pnl_pct"] + b["pnl_pct"]) / 2, R=(a["R"] + b["R"]) / 2)

VARIANTS = [("E0 live: close > prior high, at close", lambda A, i: sim(A, i)),
            ("E1 PRIMARY resting limit at prior high", lambda A, i: sim(A, i, "limit")),
            ("E1b same, fill only if high is 0.1% through", lambda A, i: sim(A, i, "limit", through=0.001)),
            ("E2 limit at prior high + 0.25 ATR", lambda A, i: sim(A, i, "limit", off=0.25)),
            ("E3 half limit, half live exit", mixed),
            ("E4 first close above entry", lambda A, i: sim(A, i, "first_profit")),
            ("E5 first close above prior close", lambda A, i: sim(A, i, "first_up")),
            ("E6 half live, half until close < prior low", lambda A, i: scaled(A, i, "trail")),
            ("E7 half live, half held to day 10", lambda A, i: scaled(A, i, "time"))]

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    S = [s for s in raw if FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"]) and "2021" <= s["d"][:4] <= "2025"]
    flags = FA.flags_by_day(); M = {s["d"]: FA.mult(flags(s["d"])) for s in S}
    print("data through", lab.load_bars()["SPY"][-1]["t"][:10], "signals", len(S))
    flat = {}
    for name, fn in VARIANTS:
        T = []
        for s in S:
            r = fn(AS[s["sym"]], s["i"])
            if r: T.append(dict(r, sym=s["sym"], t_exit=r["te"], side="long", score=s["score"]))
        flat[name] = T
    for sized in (True, False):
        print("\n=== size tilt" if sized else "\n=== flat size")
        for name, _ in VARIANTS:
            T = FA.sized(flat[name], M) if sized else flat[name]
            P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
            st = lambda a, b: research.stat([t for t in tt if a <= t["t"][:4] <= b])
            ys = "/".join(str(st(y, y)["pf_pct"]) for y in ("2021", "2022", "2023", "2024", "2025"))
            print(f"| {name} | {P['n']} | {P['win']} | {P['pf_pct']} | {P['avg_pct']} | {P['ret_pct']} | {P['mdd']} | "
                  f"{st('2021','2023')['pf_pct']} / {st('2024','2025')['pf_pct']} | {st('2025','2025')['pf_pct']} | {ys} | held {sum(t['held'] for t in tt)/len(tt):.2f} |")
    print("\n=== paired per-signal difference vs live exit (all signals, flat, % per trade); bootstrap over entry days")
    base = {(t["sym"], t["t"]): t["pnl_pct"] for t in flat[VARIANTS[0][0]]}
    for name, _ in VARIANTS[1:]:
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("all", "2021", "2025")):
            days = collections.defaultdict(list)
            for t in flat[name]:
                k = (t["sym"], t["t"])
                if k in base and a <= t["t"][:4] <= b: days[t["t"]].append(t["pnl_pct"] - base[k])
            D = list(days.values()); rng = random.Random(5); boot = []
            for _ in range(2000):
                x = [v for d in rng.choices(D, k=len(D)) for v in d]; boot.append(sum(x) / len(x))
            boot.sort(); x = [v for d in D for v in d]
            print(f"{name:46} {lbl:8} n={len(x)} mean={sum(x)/len(x):+.3f} 90% [{boot[100]:+.3f}, {boot[1899]:+.3f}]")
    print("\n=== slippage 0 / 0.10% per side on E0 and E1 (flat)")
    global SLIP
    keep = SLIP
    for sl in (0.0, 0.10):
        SLIP = sl
        for name, fn in VARIANTS[:2]:
            T = [dict(r, sym=s["sym"], t_exit=r["te"], side="long", score=s["score"]) for s in S for r in [fn(AS[s["sym"]], s["i"])] if r]
            P = lab.portfolio(T, **challenger.DEF_PORT); print(sl, name, "PF", P["pf_pct"], "ret", P["ret_pct"], "mdd", P["mdd"])
    SLIP = keep

if __name__ == "__main__":
    main()
