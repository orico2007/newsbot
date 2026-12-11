"""Lab run 195 (2026-12-11): CONFIRMATION ENTRY - wait for the bounce to start before buying (own idea; no web source).
The champion buys at the signal-day close. Here the same live signal is only bought at the close of the first later session
that shows the bounce (default: first up close within 3 sessions); no up close, no trade. Exits are the live ones, counted
from the real entry day. The size tilt stays the signal day's, so only the entry timing changes.
Backtest only; 2026 sealed (dropped). `python3 lab_confirm.py`"""
import random, statistics
from sweep import sim

SEALED_AFTER = "2025"

def up(A, i, j): return A["c"][j] > A["c"][j - 1]
def down(A, i, j): return A["c"][j] < A["c"][j - 1]
def above_signal(A, i, j): return A["c"][j] > A["c"][i]
def green(A, i, j): return A["c"][j] > A["o"][j]
def up_in_pullback(A, i, j): return up(A, i, j) and A["c"][j] <= A["h"][j - 1]
def always(A, i, j): return True

def confirm_day(A, i, cond, window):
    """first bar after the signal bar i, within `window` sessions, where cond holds; None if never (or no bar yet)."""
    for j in range(i + 1, min(len(A["c"]), i + 1 + window)):
        if cond(A, i, j): return j
    return None

def trade(A, base, j, mult):
    """the live exit rules applied to an entry at the close of bar j; size multiplier carried from the signal."""
    r = None if j is None else sim(A, j, "long", 4.0, "prevhl", 7)
    if not r or r["t"][:4] > SEALED_AFTER: return None   # a late-2025 signal must not enter in sealed 2026
    return dict(base, t=r["t"], te=r["te"], t_exit=r["te"], held=r["held"], pnl_pct=r["pnl_pct"] * mult, R=r["R"] * mult)

def delayed(AS, T, cond, window):
    """one delayed trade per champion signal that confirms; T rows carry _i (signal bar) and _m (size multiplier)."""
    out = [trade(AS[t["sym"]], t, confirm_day(AS[t["sym"]], t["_i"], cond, window), t["_m"]) for t in T]
    return [x for x in out if x]

def half_and_half(AS, T, cond, window):
    """half the size at the signal close, the other half on confirmation (never filled = stays half)."""
    out = []
    for t in T:
        d = trade(AS[t["sym"]], t, confirm_day(AS[t["sym"]], t["_i"], cond, window), t["_m"])
        out.append(dict(t, pnl_pct=(t["pnl_pct"] + (d["pnl_pct"] if d else 0)) / 2,
                        R=(t["R"] + (d["R"] if d else 0)) / 2, t_exit=max(t["t_exit"], d["t_exit"] if d else t["t_exit"])))
    return out

def random_delay(AS, T, n, window, rng):
    """null: the same number of signals, chosen at random, each entered a random 1..window sessions late."""
    pick = rng.sample(T, min(n, len(T)))
    out = [trade(AS[t["sym"]], t, t["_i"] + rng.randint(1, window), t["_m"])
           if t["_i"] + window < len(AS[t["sym"]]["c"]) else None for t in pick]
    return [x for x in out if x]

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    from lab_52wh import row
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT; cut = "2025-01-01"
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] <= "2025"]
    tilted = challenger.stack3cap(flat)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    T = [dict(t, _i=IX[t["sym"]][t["t"]], _m=(t["pnl_pct"] / f["pnl_pct"]) if f["pnl_pct"] else 1.0) for t, f in zip(tilted, flat)]
    def show(name, X):
        row(name, X, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            row("   " + lbl, FA.span(X, a, b), kw, cut)
        print("   signals traded %d/%d | sum of trade pnl per champion signal %.3f%%" % (len(X), len(T), sum(t["pnl_pct"] for t in X) / len(T)))
    show("champion (buy at signal close)", T)
    V = (("PRIMARY first up close within 3", up, 3), ("up close, next day only", up, 1), ("first up close within 5", up, 5),
         ("first close above signal close, 3", above_signal, 3), ("first green candle, 3", green, 3),
         ("up close still <= prior high, 3", up_in_pullback, 3), ("control: next close, no condition", always, 1),
         ("control: first DOWN close within 3", down, 3))
    for name, cond, w in V: show(name, delayed(AS, T, cond, w))
    show("half now + half on confirmation", half_and_half(AS, T, up, 3))
    # untilted, to check the tilt is not doing the work
    F = [dict(t, _i=IX[t["sym"]][t["t"]], _m=1.0) for t in flat]
    row("untilted champion", F, kw, cut); row("untilted PRIMARY", delayed(AS, F, up, 3), kw, cut)
    P = delayed(AS, T, up, 3); real = FA.port(P); rng = random.Random(195)
    null = [FA.port(random_delay(AS, T, len(P), 3, rng)) for _ in range(500)]
    for k in ("pf_pct", "ret_pct", "avg_pct"):
        v = [p[k] for p in null]
        print("placebo", k, "primary", real[k], "beats %", FA.percentile(real[k], v), "null median", statistics.median(v))
    # diagnostic only (uses the future): how the champion's own trades did by what happened the next day
    for lbl, cond in (("next day up", up), ("next day down/flat", lambda A, i, j: not up(A, i, j))):
        g = [t for t in T if confirm_day(AS[t["sym"]], t["_i"], cond, 1)]
        print("diag champion trades,", lbl, len(g), "avg %.2f%%" % statistics.mean(t["pnl_pct"] / t["_m"] for t in g),
              "win %.1f" % (100 * statistics.mean(t["pnl_pct"] > 0 for t in g)))

if __name__ == "__main__":
    main()
