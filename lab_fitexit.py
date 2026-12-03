"""Lab run 124 (2026-12-03): "back to the 20d trend line" exits for the live mean-reversion setup. The entry asks for a
20d regression-residual z < -1.5; this asks whether the exit should be tied to the same line. Own idea. Backtest only.
Same-close fills (as the champion), 2026 entries dropped (sealed)."""
import statistics
import lab, sweep, challenger, research
import portfolio_test as PT
import lab_filteraudit as FA
from sweep import SLIP
from lab_zscore import zreg
from lab_breadth import breadth_series
from lab_sector import feats

HOLD, STOP = 7, 4.0

def fit_now(c, i, n=20):
    """value of the n-day least-squares line at day i (uses closes up to i only)."""
    y = c[i - n + 1:i + 1]; mx = (n - 1) / 2; my = sum(y) / n
    b = sum((k - mx) * (v - my) for k, v in enumerate(y)) / sum((k - mx) ** 2 for k in range(n))
    return my + b * (n - 1 - mx)

def sim_exit(A, i, rule, hold=HOLD, stop_k=STOP):
    """long trade from the close of day i; stop as sweep.sim; `rule(A, i, j)` decides the close exit on day j."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; atr = A["atr"][i]; last = min(len(c) - 1, i + hold)
    if not atr or last <= i: return None
    entry = c[i] * (1 + SLIP / 100); stop = entry - stop_k * atr; px, jx = None, last
    for j in range(i + 1, last + 1):
        if o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if rule(A, i, j): px, jx = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "te": A["t"][jx], "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": jx - i}

prevhl = lambda A, i, j: A["c"][j] > A["h"][j - 1]
def line(th): return lambda A, i, j: zreg(A, j, 20) >= th
frozen = lambda A, i, j: A["c"][j] >= fit_now(A["c"], i)   # target fixed on the signal day

VARIANTS = [
    ("LIVE ref: prior high, hold 7", prevhl, 7),
    ("back to line (z>=0), hold 7", line(0), 7),
    ("back to line (z>=0), hold 10", line(0), 10),
    ("half way (z>=-0.5), hold 7", line(-0.5), 7),
    ("prior high OR z>=0, hold 7", lambda A, i, j: prevhl(A, i, j) or line(0)(A, i, j), 7),
    ("prior high AND z>=0, hold 7", lambda A, i, j: prevhl(A, i, j) and line(0)(A, i, j), 7),
    ("frozen line target, hold 7", frozen, 7),
    ("prior high OR frozen target, hold 7", lambda A, i, j: prevhl(A, i, j) or frozen(A, i, j), 7),
]

def trades(AS, raw, rule, hold):
    out = []
    for s in raw:
        r = sim_exit(AS[s["sym"]], s["i"], rule, hold)
        if r: out.append(dict(r, sym=s["sym"], t_exit=r["te"], side="long", score=s["score"]))
    return out

def show(name, T):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    st = lambda a, b: research.stat([t for t in tt if a <= t["t"][:4] <= b])["pf_pct"]
    ys = {y: st(y, y) for y in sorted({t["t"][:4] for t in tt})}
    hd = statistics.mean(t["held"] for t in tt)
    print(f"{name:38} n={P['n']:4} win={P['win']:5} PF={P['pf_pct']:5} ret={P['ret_pct']:5} mdd={P['mdd']:4} held={hd:.1f} | "
          f"21-23 {st('2021','2023')} 24-25 {st('2024','2025')} | L12(2025) {st('2025','2025')} | {ys}")

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    sig = [s for s in raw if FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"]) and s["d"][:4] < "2026"]
    print("signals before 2026:", len(sig), "variants:", len(VARIANTS) - 1)
    for tilt in (False, True):
        print("\n=== live size tilt (PF size-weighted)" if tilt else "=== flat size")
        for nm, rule, hold in VARIANTS:
            T = trades(AS, sig, rule, hold)
            show(nm, challenger.stack3cap(T) if tilt else T)
