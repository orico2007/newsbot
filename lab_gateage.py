"""Lab run 189 (2026-12-10): AGE OF THE SPY>200d GATE and hysteresis bands (own idea). Is a signal taken right after SPY
gets back above its 200d weaker than one deep into an above-200d stretch? Does an entry/exit band beat the plain cross?
Run 16 swapped in other gates, run 78 looked at the STOCK's trend age; neither asked this. Backtest only.
`python3 lab_gateage.py` uses 2021-25 only; `python3 lab_gateage.py 2026` is the one-time look at the frozen primary."""
import random, statistics, sys
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
import lab_filteraudit as FA
from lab_breadth import breadth_series
from lab_sector import feats

PRIMARY = 10   # skip while the gate has been on for this many sessions or fewer (fixed before the first run)

def ratios(closes, n=200):
    """close / SMA(n) per bar, None during warm-up."""
    return [closes[i] / (sum(closes[i - n + 1:i + 1]) / n) if i >= n - 1 else None for i in range(len(closes))]

def gate_state(rs, on=1.0, off=1.0):
    """per bar (is_on, age). The gate turns on when ratio > on and off when ratio <= off; age = sessions on, 1 = first."""
    out, live, age = [], False, 0
    for r in rs:
        if r is None: live = False
        elif live: live = r > off
        else: live = r > on
        age = age + 1 if live else 0
        out.append((live, age))
    return out

def spy_states(on=1.0, off=1.0):
    spy = lab.load_bars()["SPY"]
    return {b["t"][:10]: s for b, s in zip(spy, gate_state(ratios([b["c"] for b in spy]), on, off))}

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)); cache = {}
    S = spy_states()
    print("gate mismatch vs live gate:", sum(bool(s["gate"]) != S[s["d"][:10]][0] for s in raw), "of", len(raw))
    def trades(state=None, **ch):
        R = raw if state is None else [dict(s, gate=state[s["d"][:10]][0]) for s in raw]
        flat = FA.build(AS, R, cache, **ch); T = challenger.stack3cap(flat)
        return [dict(t, _flat=f["pnl_pct"], age=S[t["t"][:10]][1]) for t, f in zip(T, flat)]
    ALL = trades()
    if sys.argv[1:] == ["2026"]:
        T = [t for t in ALL if t["t"][:4] == "2026"]
        row("2026 champion", T, kw, "2026-01-01")
        row("2026 primary: skip age<=10", [t for t in T if t["age"] > PRIMARY], kw, "2026-01-01")
        v = [t["_flat"] for t in T if t["age"] <= PRIMARY]
        print("2026 fresh signals:", len(v), "avg", round(statistics.mean(v), 2) if v else None)
        sys.exit()
    cut = "2025-01-01"
    def sealed(T): return [t for t in T if t["t"][:4] <= "2025"]
    def show(name, T):
        P = row(name, T, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            if FA.span(T, a, b): row("   " + lbl, FA.span(T, a, b), kw, cut)
        return P
    T = sealed(ALL); show("champion", T)
    print("\n== flat avg per signal by gate age")
    for lo, hi in ((1, 5), (6, 10), (11, 20), (21, 60), (61, 150), (151, 999)):
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            v = [t for t in FA.span(T, a, b) if lo <= t["age"] <= hi]
            if v: print(f"  age {lo:3}-{hi:3} {lbl}: n={len(v):3} days={len({t['t'] for t in v}):2} avg={statistics.mean(t['_flat'] for t in v):+.2f} "
                        f"win={100 * sum(t['_flat'] > 0 for t in v) / len(v):.0f}")
    print("\n== skip filters")
    for k in (3, 5, 10, 20, 40):
        show(f"skip age<={k}" + (" PRIMARY" if k == PRIMARY else ""), [t for t in T if t["age"] > k])
    row("control: ONLY age<=20", [t for t in T if t["age"] <= 20], kw, cut)
    print("\n== replacement gates")
    for nm, on, off in (("enter >+1%, exit <=0", 1.01, 1.0), ("enter >+2%, exit <=0", 1.02, 1.0),
                        ("band +1% / -1%", 1.01, 0.99), ("band +2% / -2%", 1.02, 0.98), ("enter >0, exit <=-2%", 1.0, 0.98)):
        show(nm, sealed(trades(spy_states(on, off))))
    print("\n== placebo for the primary: random whole-day removals of the same size")
    fresh = [t for t in T if t["age"] <= PRIMARY]; keep = [t for t in T if t["age"] > PRIMARY]
    print("fresh signals removed:", len(fresh), "days:", len({t["t"] for t in fresh}))
    print(FA.placebo(keep, T, True))
