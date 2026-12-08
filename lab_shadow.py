"""Lab run 167 (2026-12-08): signal-day lower and upper shadow (intraday rejection of the low / of the high) as conditioners of the
live vol60+zreg setup (own idea; no shadow/hammer feature in the log; run 30 candle test used lower-low, inside day, body and range).
Pre-registered: choose on 2021-23 PF, confirm on 2024-25; 2026 not used for the choice. Backtest only."""
import datetime
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

def shadows(A, i):
    """(lower shadow, upper shadow) as fractions of the day's range; None if no range."""
    o, h, l, c = A["o"][i], A["h"][i], A["l"][i], A["c"][i]
    rng = h - l
    if rng <= 0: return None
    return (min(o, c) - l) / rng, (h - max(o, c)) / rng

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(spy) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    live = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        if B.get(t["t"][:10], (0, 0))[0] >= .10:
            i = IX[t["sym"]].get(t["t"][:10]); v = challenger.vol60(AS[t["sym"]], i)
            if v is not None and v >= 1.75 and i is not None and i >= 65 and zreg(AS[t["sym"]], i, 20) < -1.5:
                sh = shadows(AS[t["sym"]], i)
                if sh is None: continue
                live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0), _lo=sh[0], _up=sh[1]))
    row("LIVE (vol60+zreg)", live, kw, cut)
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    for key, nm in (("_lo", "lower shadow"), ("_up", "upper shadow")):
        s = sorted(t[key] for t in live); q1, q2 = s[len(s)//3], s[2*len(s)//3]
        print(f"{nm}: terciles {q1:.3f} / {q2:.3f}")
        row(nm + " low third", [t for t in live if t[key] <= q1], kw, cut)
        row(nm + " mid third", [t for t in live if q1 < t[key] <= q2], kw, cut)
        row(nm + " high third", [t for t in live if t[key] > q2], kw, cut)
        row(nm + " skip low third", [t for t in live if t[key] > q1], kw, cut)
        row(nm + " skip high third", [t for t in live if t[key] <= q2], kw, cut)
        for en, f in (("early 21-23", early), ("late 24-25", late)):
            row(f"  {en} ref", [t for t in live if f(t)], kw, cut)
            row(f"  {en} skip low", [t for t in live if f(t) and t[key] > q1], kw, cut)
            row(f"  {en} skip high", [t for t in live if f(t) and t[key] <= q2], kw, cut)
    print("variants tried: 4 skip rules (+ tercile splits) (run167)")
