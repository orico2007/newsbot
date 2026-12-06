"""Lab run 150 (2026-12-06): stale (dead) tickers in the live scan (own idea / data audit). Block's ticker changed SQ -> XYZ in
January 2025, so SQ's history stops at 2025-01-17, but the live scan kept using it: its frozen 3-day return counted as today's in
the XLF peer ranking and its frozen RSI(2) in the breadth count. Replays the live Engine._mr_scan on every session since the
rename with the stale guard off (old behaviour) and on (fixed) and counts what differs. No returns are used to choose anything.
Usage: python3 lab_stale.py"""
import datetime, logging
import lab, bot, mr, market, lab_parity as P
from rules_loader import load_rules

RENAMED = "2025-01-21"

def scan(engine, bars, dates, universe, day, guard):
    """like lab_parity.scan_day, but keeps symbols whose history ended earlier, as the live data feed does."""
    data = {}
    for s in universe + ["SPY"]:
        if s in bars:
            w = P.window(bars[s], dates[s], day)
            if w: data[(s, "1Day")] = w
    spy = data.get(("SPY", "1Day"))
    engine.picked = []
    if not spy or len(spy) < 200 or spy[-1]["t"][:10] != day: return []
    engine.mkt.spy_above200 = spy[-1]["c"] > sum(b["c"] for b in spy[-200:]) / 200
    engine.b.bar_data = data
    keep = bot.STALE_DAYS
    bot.STALE_DAYS = keep if guard else 10 ** 6
    try: engine._mr_scan(datetime.datetime.fromisoformat(day + "T19:45:00+00:00"))
    finally: bot.STALE_DAYS = keep
    return [s for s, _, _ in engine.picked]

def compare(old, new, top=4):
    """old/new: {day: [syms in rank order]}."""
    days = sorted(set(old) | set(new))
    return dict(days=len(days), signals_old=sum(map(len, old.values())), signals_new=sum(map(len, new.values())),
                set_diff=[d for d in days if set(old.get(d, [])) != set(new.get(d, []))],
                order_diff=[d for d in days if old.get(d, []) != new.get(d, [])],
                top_diff=[d for d in days if set(old.get(d, [])[:top]) != set(new.get(d, [])[:top])],
                multi=sum(len(old.get(d, [])) > 1 for d in days), crowded=sum(len(old.get(d, [])) > top for d in days))

def main():
    logging.disable(logging.WARNING)
    bars = lab.load_bars(); dates = {s: [b["t"][:10] for b in v] for s, v in bars.items()}
    rules = load_rules(); engine = P.Replay(rules); uni = P.live_universe(rules)
    last = dates["SPY"][-1]
    print("data through", last, "| stale in live universe today:",
          {s: dates[s][-1] for s in bot.stale_symbols({s: bars[s] for s in uni if s in bars})})
    for s_ in bot.stale_symbols({s: bars[s] for s in uni if s in bars}):
        c = [b["c"] for b in bars[s_]]
        print(f"  {s_}: frozen 3-day return {(c[-1] / c[-4] - 1) * 100:+.2f}%, RSI2 {mr._rsi(c):.0f} (counted as 'not oversold' in breadth)")
    old, new = {}, {}
    for day in (d for d in dates["SPY"] if d >= RENAMED):
        for guard, out in ((False, old), (True, new)):
            got = scan(engine, bars, dates, uni, day, guard)
            if got: out[day] = got
    r = compare(old, new)
    print(f"sessions since rename with a signal: {r['days']} (multi-candidate {r['multi']}, more than 4: {r['crowded']})")
    print(f"qualified signals old {r['signals_old']} / fixed {r['signals_new']}; days with a different signal set {len(r['set_diff'])}, "
          f"different order {len(r['order_diff'])}, different top 4 {len(r['top_diff'])}")
    for d in sorted(set(r["set_diff"] + r["order_diff"])): print("  ", d, "old", old.get(d), "fixed", new.get(d))

    xlf = [p for p in uni if market.SECTOR_OF.get(p) == "XLF" and p in bars]
    r3 = lambda p, d: (lambda w: (w[-1]["c"] / w[-4]["c"] - 1) * 100 if len(w) > 3 else None)(P.window(bars[p], dates[p], d))
    gaps = []
    for d in (d for d in dates["SPY"] if d >= RENAMED):
        for sym in (x for x in xlf if x != "SQ"):
            a = [v for p in xlf if p != sym and (v := r3(p, d)) is not None]
            b = [v for p in xlf if p not in (sym, "SQ") and (v := r3(p, d)) is not None]
            if a and b: gaps.append(sum(a) / len(a) - sum(b) / len(b))
    print(f"XLF sector-3d error from SQ: mean {sum(gaps) / len(gaps):+.2f} points, max abs {max(map(abs, gaps)):.2f}")

if __name__ == "__main__":
    main()
