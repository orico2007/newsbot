"""Lab run 185 (2026-12-10): STOP MECHANICS of the live setup (own idea; no web source). Earlier runs varied the stop DISTANCE,
structure and trailing; none changed what TRIGGERS it. Live and every backtest use a resting stop hit by any intraday print.
Tested: stop judged on the daily close only, with or without a wider resting catastrophe stop, next-open fill, a stop armed only
from the second day, and no stop. 2026 sealed (dropped). Backtest only."""
from sweep import SLIP

def exit_trade(A, i, hold=7, rest_k=4.0, close_k=None, next_open=False, arm=1):
    """long entry at close[i]. rest_k: resting stop (ATR) filled intraday, live from bar i+arm; close_k: sell when the close is
    at/below entry - close_k*ATR (that close, or the next open). Exit on close > prior high or after `hold` bars. None = no stop."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; atr = A["atr"][i]
    if not atr: return None
    entry = c[i] * (1 + SLIP / 100); last = min(len(c) - 1, i + hold)
    if last <= i: return None
    rest = entry - rest_k * atr if rest_k else None; soft = entry - close_k * atr if close_k else None
    px, je, why = None, last, "time"
    for j in range(i + 1, last + 1):
        if rest is not None and j >= i + arm:
            if o[j] <= rest: px, je, why = o[j], j, "rest"; break
            if l[j] <= rest: px, je, why = rest, j, "rest"; break
        if soft is not None and c[j] <= soft:
            je = j + 1 if next_open and j + 1 < len(c) else j
            px, why = (o[je] if je > j else c[j]), "close"; break
        if c[j] > h[j - 1]: px, je, why = c[j], j, "bounce"; break
    if px is None: px = c[last]
    px *= 1 - SLIP / 100; pnl = (px - entry) / entry * 100; k = close_k or rest_k or 4.0
    return {"t": A["t"][i], "te": A["t"][je], "pnl_pct": pnl, "R": pnl / (k * atr / entry * 100), "held": je - i,
            "why": why, "px": entry}

VARIANTS = [   # fixed before the first run; V1 is the primary
    ("champion: resting 4 ATR", {}),
    ("V1 close-only 4 ATR (PRIMARY)", dict(rest_k=None, close_k=4.0)),
    ("V2 close 3 ATR + resting 6 ATR", dict(rest_k=6.0, close_k=3.0)),
    ("V3 close 4 ATR + resting 6 ATR", dict(rest_k=6.0, close_k=4.0)),
    ("V4 close-only 4 ATR, next-open fill", dict(rest_k=None, close_k=4.0, next_open=True)),
    ("V5 resting 4 ATR from day 2", dict(arm=2)),
    ("V6 no stop (control)", dict(rest_k=None)),
]

def main():
    import lab, sweep, challenger, lab_filteraudit as FA, lab_smallacct as SA
    from lab_52wh import row
    from lab_breadth import breadth_series
    from lab_sector import feats
    import portfolio_test as PT
    AS, ctx = sweep.load_all(); bars = lab.load_bars(); PT.gate_ok = challenger.gate2
    kw = challenger.DEF_PORT; cut = "2025-01-01"
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    cal = [d for d in sweep.build(bars["SPY"])["t"] if "2021" <= d[:4] <= "2025"]
    sigs = [s for s in raw if FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"]) and s["d"][:4] <= "2025"]
    print("data to", bars["SPY"][-1]["t"][:10], "signals 2021-25:", len(sigs))
    base = None
    for name, p in VARIANTS:
        flat, ids = [], []
        for s in sigs:
            r = exit_trade(AS[s["sym"]], s["i"], **p)
            if r: flat.append(dict(r, sym=s["sym"], t_exit=r["te"], side="long", score=s["score"])); ids.append((s["sym"], s["d"]))
        if base is None:
            base = dict(zip(ids, flat))
            ref = {(t["sym"], t["t"]): t["pnl_pct"] for t in FA.build(AS, raw)}
            assert all(abs(ref[k] - t["pnl_pct"]) < 1e-9 for k, t in base.items()), "champion exit differs from sweep.sim"
        T = challenger.stack3cap(flat)
        print()
        row(name, T, kw, cut)
        row("   2021-23", [t for t in T if t["t"][:4] <= "2023"], kw, cut)
        row("   2024-25", [t for t in T if t["t"][:4] >= "2024"], kw, cut)
        ch = [(t["pnl_pct"], base[k]["pnl_pct"], k) for k, t in zip(ids, flat) if k in base and abs(t["pnl_pct"] - base[k]["pnl_pct"]) > 1e-9]
        worst = sorted(t["pnl_pct"] for t in flat)[:5]
        why = {w: sum(t["why"] == w for t in flat) for w in ("rest", "close", "bounce", "time")}
        print(f"   exits {why} | changed {len(ch)}: better {sum(a > b for a, b, _ in ch)}, worse {sum(a < b for a, b, _ in ch)}, "
              f"sum of flat pnl diff {sum(a - b for a, b, _ in ch):+.1f} | worst5 {[round(x, 1) for x in worst]}")
        dy = {}
        for a, b, k in ch: dy[k[1][:4]] = round(dy.get(k[1][:4], 0) + a - b, 1)
        print("   flat pnl diff by year", dict(sorted(dy.items())))
        R = SA.simulate(flat, closes, cal, cash0=100000.0, size_pct=10, max_pos=12, per_day=4, gross_pct=90.0)
        eq = [v for _, v in R["curve"]]
        print(f"   $100k flat, marked daily: ret {100 * (eq[-1] / 100000 - 1):.1f}% max DD {SA.max_dd(eq):.1f}%")

if __name__ == "__main__":
    main()
