"""Lab (daily round 2026-11-30): confirmation / tolerance bands on the live SPY>200d gate. SPY has been crossing its 200d average:
does waiting N closes above it (anti-whipsaw), or tolerating a small dip below it, help the live-like setup? Backtest only.
Choose on 2021-23, check on 2024-25; 2026 is not printed."""
import lab, sweep, challenger
import portfolio_test as PT
import lab_filteraudit as FA
from lab_breadth import breadth_series
from lab_sector import feats

def gate_days(closes, dates, confirm=1, band=0.0, n=200):
    """date -> True when each of the last `confirm` closes is above (1 - band/100) x its own n-day average. No look-ahead."""
    ok = [i >= n - 1 and closes[i] > (1 - band / 100) * sum(closes[i - n + 1:i + 1]) / n for i in range(len(closes))]
    return {d: i >= confirm - 1 and all(ok[i - confirm + 1:i + 1]) for i, d in enumerate(dates)}

VARIANTS = [("live (1 close above)", {}), ("confirm 2", {"confirm": 2}), ("confirm 3", {"confirm": 3}), ("confirm 5", {"confirm": 5}),
            ("confirm 10", {"confirm": 10}), ("band -1%", {"band": 1}), ("band -2%", {"band": 2}), ("band -3%", {"band": 3})]

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)); cache = {}
    SA = sweep.build(lab.load_bars()["SPY"])
    print("| Gate | n 21-25 | PF | Return % | DD % | PF 2021/22/23/24/25 | PF/ret 21-23 | PF/ret 24-25 |")
    for name, kw in VARIANTS:
        g = gate_days(SA["c"], SA["t"], **kw)
        sig = [dict(s, gate=g.get(s["d"], False)) for s in raw] if kw else raw
        T = FA.span(challenger.stack3cap(FA.build(AS, sig, cache)), "2021", "2025")
        def p(a, b): return FA.port(FA.span(T, a, b))
        P = FA.port(T); e, l = p("2021", "2023"), p("2024", "2025")
        yrs = "/".join(str(p(y, y)["pf_pct"]) for y in ("2021", "2022", "2023", "2024", "2025"))
        print(f"| {name} | {P['n']} | {P['pf_pct']} | {P['ret_pct']} | {P['mdd']} | {yrs} | {e['pf_pct']} / {e['ret_pct']} | {l['pf_pct']} / {l['ret_pct']} |")

if __name__ == "__main__":
    main()
