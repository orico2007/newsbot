"""Lab run 236 (2026-12-16): SCALE OUT of the champion's dips (own idea; grep for scale out / partial exit found nothing).
Half is sold at the live exit (first close above the prior day's high). Only when the live exit was that trigger (not the
stop or the 7-day time limit), the other half stays, with the same 4 ATR stop, up to 10 sessions from entry, until a
second rule fires. Rules fixed before the first run (2026 sealed for every choice): next = another close above the prior
day's high; lo = first close below the prior day's low; ma5 = first close below the 5-day average; rsi90 = first
RSI(2) > 90. Pick on 2021-23 PF, confirm 2024-25. The blended trade keeps a full slot until the last half is sold
(conservative). Same size tilt per trade as the champion. Backtest only. Usage: python3 lab_scaleout.py"""
import datetime, statistics
import lab, sweep, challenger
from lab_52wh import row

CAP, STOP = 10, 4.0
RULES = ("next", "lo", "ma5", "rsi90")

def second_leg(A, j, last, stop, rule):
    """(raw exit price, exit index) of the half kept after the live exit at bar j; (None, j) if no bar is left."""
    c, o, h, l = A["c"], A["o"], A["h"], A["l"]
    last = min(last, len(c) - 1)
    for k in range(j + 1, last + 1):
        if o[k] <= stop: return o[k], k
        if l[k] <= stop: return stop, k
        if rule == "next" and c[k] > h[k - 1]: return c[k], k
        if rule == "lo" and c[k] < l[k - 1]: return c[k], k
        if rule == "ma5" and A["s5"][k] and c[k] < A["s5"][k]: return c[k], k
        if rule == "rsi90" and A["r2"][k] is not None and A["r2"][k] > 90: return c[k], k
    return (c[last], last) if last > j else (None, j)

def triggered(A, j, stop):
    """True when the live exit at bar j was the close-above-prior-high trigger, not the stop or the time limit."""
    return A["o"][j] > stop and A["l"][j] > stop and A["c"][j] > A["h"][j - 1]

def blend(A, i, j, first_pnl, rule):
    """(half-and-half pnl %, last exit index, second-half pnl % or None) for a flat-size trade entered at bar i."""
    entry = A["c"][i] * (1 + sweep.SLIP / 100); stop = entry - STOP * A["atr"][i]
    if not triggered(A, j, stop): return first_pnl, j, None
    px, k = second_leg(A, j, i + CAP, stop, rule)
    if px is None: return first_pnl, j, None
    p2 = (px * (1 - sweep.SLIP / 100) - entry) / entry * 100
    return (first_pnl + p2) / 2, k, p2

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    print("data through", last, "| trades:", len(tl))
    row("CHAMPION (tilted)", tl, kw, cut)
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    row("early 21-23 ref", [t for t in tl if early(t)], kw, cut); row("late 24-25 ref", [t for t in tl if late(t)], kw, cut)
    E = {}
    for rule in RULES:
        V, extra, days = [], [], []
        for f, t in zip(flat, tl):
            A = AS[t["sym"]]; i = IX[t["sym"]][t["t"]]; j = IX[t["sym"]][f["te"]]
            p, k, p2 = blend(A, i, j, f["pnl_pct"], rule)
            m = t["pnl_pct"] / f["pnl_pct"] if f["pnl_pct"] else 1.0
            V.append(dict(t, pnl_pct=p * m, R=p * m / (t["pnl_pct"] / t["R"]) if t["R"] else 0, t_exit=A["t"][k], te=A["t"][k], held=k - i))
            if p2 is not None and t["t"][:4] <= "2025": extra.append(p2 - f["pnl_pct"]); days.append(k - j)
        row(f"half + half({rule})", V, kw, cut)
        E[rule] = row(f"  early {rule}", [t for t in V if early(t)], kw, cut)["pf_pct"]
        row(f"  late  {rule}", [t for t in V if late(t)], kw, cut)
        se = statistics.stdev(extra) / len(extra) ** .5
        print(f"      kept half vs selling it at the trigger, 2021-25 flat: n={len(extra)} avg={statistics.mean(extra):+.3f}% "
              f"(t={statistics.mean(extra) / se:+.2f}) better {100 * sum(x > 0 for x in extra) / len(extra):.0f}% "
              f"extra sessions={statistics.mean(days):.2f}")
    print("EARLY PICK:", max(E, key=E.get))
    print("variants tried: 4 (run236)")
