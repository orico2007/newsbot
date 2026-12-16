"""Daily round 2026-12-16: close open mean-reversion positions when the SPY>200d gate turns off during the hold? (own idea;
the log had no such exit). The entry gate stays as live. Pre-registered: 'all' = exit at that day's close; 'losers' = only if the
close is below the entry; 'winners' = the control (only if not below). Judged on 2021-23 and 2024-25, 2026 sealed. Backtest only."""
import datetime
import lab, sweep, challenger, lab_breadth
import portfolio_test as PT
from sweep import SLIP
from lab_52wh import row
from lab_sector import feats
import lab_filteraudit as FA

MODES = ("all", "losers", "winners")

def gate_off_days(dates, closes, n=200):
    """dates (YYYY-MM-DD) on which the close is at or below its n-day average (the live gate is off)."""
    return {dates[i] for i in range(n - 1, len(closes)) if closes[i] <= sum(closes[i - n + 1:i + 1]) / n}

def cut_exit(A, i, r, off, mode):
    """Move the exit of sim result r to the first gate-off close before its normal exit day (the stop keeps priority that day)."""
    j_end = i + r["held"]
    entry = A["c"][i] * (1 + SLIP / 100)
    for j in range(i + 1, j_end):
        if A["t"][j][:10] not in off: continue
        c = A["c"][j]
        if mode == "losers" and c >= entry: continue
        if mode == "winners" and c < entry: continue
        px = c * (1 - SLIP / 100); pnl = (px - entry) / entry * 100
        risk = r["pnl_pct"] / r["R"] if r["R"] else None
        return dict(r, pnl_pct=pnl, R=pnl / risk if risk else 0.0, held=j - i, te=A["t"][j], t_exit=A["t"][j])
    return r

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    off = gate_off_days([b["t"][:10] for b in spy], [b["c"] for b in spy])
    base = FA.build(AS, FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), feats(AS)))
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    V = {"champion": base} | {m: [cut_exit(AS[t["sym"]], IX[t["sym"]][t["t"]], t, off, m) for t in base] for m in MODES}
    for m in MODES:
        ch = [(a, b) for a, b in zip(base, V[m]) if a["te"] != b["te"]]
        if ch: print(f"{m}: {len(ch)} signals changed, avg before {sum(a['pnl_pct'] for a,_ in ch)/len(ch):.2f}% after {sum(b['pnl_pct'] for _,b in ch)/len(ch):.2f}%")
    for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("2021-25", "2021", "2025")):
        print("==", lbl)
        for nm, T in V.items():
            row(nm, [t for t in challenger.stack3cap(T) if a <= t["t"][:4] <= b], kw, cut)
