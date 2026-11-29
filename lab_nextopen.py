"""Daily round 2026-11-29: decide on the OFFICIAL close, fill at the NEXT open (a way around the partial-bar problem of lab run 93).
Live vol60+zreg setup, hold 7, 4 ATR stop below the fill, exit on close > prior high. Backtest only."""
import datetime
import lab, challenger
from sweep import SLIP
from lab_52wh import row
from lab_smallacct import live_trades, load

def next_open(A, i, k=4.0, hold=7):
    """long: signal on bar i, fill at open of i+1; exits may happen from the fill day's close on; time stop i+hold as live."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; n = len(c); atr = A["atr"][i]
    last = min(n - 1, i + hold)
    if last <= i or not atr: return None
    entry = o[i + 1] * (1 + SLIP / 100); stop = entry - k * atr; px, jx = None, last
    for j in range(i + 1, last + 1):
        if j > i + 1 and o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if c[j] > h[j - 1]: px, jx = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) / entry - 1) * 100
    return {"t_exit": A["t"][jx], "te": A["t"][jx], "pnl_pct": pnl, "R": pnl / (k * atr / entry * 100), "held": jx - i}

if __name__ == "__main__":
    AS, ctx, bars, closes = load(); T = live_trades(AS, ctx)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    A_ALL, A_DN = [], []
    for t in T:
        A = AS[t["sym"]]; i = IX[t["sym"]][t["t"]]; r = next_open(A, i)
        if r is None: continue
        x = dict(t, **r); A_ALL.append(x)
        if A["o"][i + 1] <= A["c"][i]: A_DN.append(x)
    cal = [d for d in AS["AAPL"]["t"] if d >= min(t["t"] for t in T)]
    cut = (datetime.date.fromisoformat(cal[-1][:10]) - datetime.timedelta(days=365)).isoformat()
    print("data through", cal[-1][:10])
    for nm, S in [("close fill (documented)", T), ("next-open fill", A_ALL), ("next-open, only if open <= signal close", A_DN)]:
        row(nm, S, challenger.DEF_PORT, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            row(f"   {lbl}", [x for x in S if a <= x["t"][:4] <= b], challenger.DEF_PORT, cut)
