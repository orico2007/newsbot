"""Lab run 114 (2026-12-01): LIVE-CODE PARITY REPLAY (own idea). Runs the live bot's own Engine._mr_scan (mr.detect, breadth,
vol60, regression z, peer ranking, size tilt) on every historical session, point-in-time, with the same 900-calendar-day history
window live uses, and compares what it would have bought with the backtest champion (challenger.live_like). Backtest only: no
orders, no journal, no alerts. Not replayed (no history / already measured): news and revenue veto, market-gate veto (run 91),
partial bar (run 93), earnings blackout, slots taken by other strategies (run 105).
Usage: python3 lab_parity.py"""
import bisect, datetime, statistics
import lab, sweep, challenger, market, mr, bot, lab_breadth, lab_sector, lab_filteraudit as FA
from broker import MockBroker
from rules_loader import load_rules
from sweep import sim
from lab_52wh import row

class Replay(bot.Engine):
    """the live engine with every side effect and every unreplayable veto switched off; entries are recorded, not sent."""
    def __init__(self, rules):
        super().__init__(MockBroker(), None, rules, {"meta": {}})
        self.mkt.spy_above200 = True
        self.picked = []
    def _j(self, *a, **k): pass
    def _gate(self, sym, side): return True, "gate not replayed", 0.0
    def _mr_news(self, now, sym, cfg): return False, 0, ""
    def _enter_signal(self, now, sym, strategy, sig, sc, why, is_open, daily=None):
        self.picked.append((sym, sig, self._mr_tilt))
        return False          # never counts toward new_per_day, so the whole ranked candidate list is recorded

def window(rows, dates, day, days=900):
    """the bars live would have at `day`: everything from `day - days` calendar days up to and including `day`."""
    lo = (datetime.date.fromisoformat(day) - datetime.timedelta(days=days)).isoformat()
    return rows[bisect.bisect_left(dates, lo):bisect.bisect_right(dates, day)]

def scan_day(engine, bars, dates, universe, day):
    """run the live scan for one session; returns [(sym, Signal, tilt)] in live rank order."""
    data = {}
    for s in universe + ["SPY"]:
        if s not in bars: continue
        w = window(bars[s], dates[s], day)
        if w and w[-1]["t"][:10] == day: data[(s, "1Day")] = w
    spy = data.get(("SPY", "1Day"))
    engine.picked = []
    if not spy or len(spy) < 200: return []
    engine.mkt.spy_above200 = spy[-1]["c"] > sum(b["c"] for b in spy[-200:]) / 200
    engine.b.bar_data = data
    engine._mr_scan(datetime.datetime.fromisoformat(day + "T19:45:00+00:00"))
    return engine.picked

def live_universe(rules):
    uni = list(rules["swing"]["watchlist"])
    return uni + [x for x in market.SECTOR_OF if x.isalpha() and x not in uni]

def weekday_hold(dates, i, hold=7):
    """sessions until live's time stop fires: it counts weekdays (market holidays included), the backtest counts sessions."""
    for j in range(i + 1, len(dates)):
        if bot.weekdays_between(dates[i], dates[j]) >= hold: return j - i
    return hold

def sim_live(A, i, hold=7, stop=4.0, take=8.0):
    """sweep.sim(prevhl) plus live's bracket take-profit at signal close + `take` ATR (filled at the open if it gaps over)."""
    base = sim(A, i, "long", stop, "prevhl", hold)
    if base is None or take is None: return base
    level = A["c"][i] + take * A["atr"][i]; entry = A["c"][i] * (1 + sweep.SLIP / 100)
    low = entry - stop * A["atr"][i]
    for j in range(i + 1, i + base["held"] + 1):
        if A["o"][j] <= low or (A["l"][j] <= low and A["o"][j] < level): break      # stop first (conservative)
        if A["h"][j] >= level:
            px = max(A["o"][j], level) * (1 - sweep.SLIP / 100)
            pnl = (px - entry) / entry * 100
            return {"t": A["t"][i], "te": A["t"][j], "pnl_pct": pnl, "R": pnl / (stop * A["atr"][i] / entry * 100), "held": j - i}
    return base

def build(AS, picks, weekdays=False, take=None, tilt="live", champ_mult=None):
    """picks: {day: [(sym, tilt)] in live order} -> trade list; score keeps live's order."""
    out, capped = [], 0
    for day, cands in picks.items():
        for rank, (sym, m) in enumerate(cands):
            A = AS[sym]; i = A["ix"][day]
            if i >= len(A["c"]) - 2: continue
            hold = weekday_hold(A["t"], i) if weekdays else 7
            r = sim_live(A, i, hold=hold, take=take)
            if not r: continue
            w = 1.0 if tilt is None else (m if tilt == "live" else champ_mult.get(day, m))
            t = dict(r, sym=sym, t_exit=r["te"], side="long", score=-rank)
            t["pnl_pct"] *= w; t["R"] *= w
            out.append(t)
    return out

def keys(trades): return {(t["t"], t["sym"]) for t in trades}

def main():
    bars = lab.load_bars(); AS, ctx = sweep.load_all()
    for A in AS.values(): A["ix"] = {d: i for i, d in enumerate(A["t"])}
    dates = {s: [b["t"][:10] for b in v] for s, v in bars.items()}
    rules = load_rules(); engine = Replay(rules); uni = live_universe(rules)
    last = dates["SPY"][-1]; cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    print("data through", last, "| live universe", len(uni), "| in cache", sum(s in bars for s in uni),
          "| backtest universe", len(AS), "| only live", sorted(set(uni) - set(AS)), "| only backtest", sorted(set(AS) - set(uni)))

    # backtest side: every qualified signal before slot limits
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    bt_all = FA.build(AS, raw)
    # live side: the real scan on every session that has an entry day the backtest could use
    picks = {}
    for day in (d for d in dates["SPY"] if d >= "2021-01-01"):
        got = [(s, m) for s, _, m in scan_day(engine, bars, dates, uni, day) if s in AS and 205 <= AS[s]["ix"][day] < len(AS[s]["c"]) - 2]
        if got: picks[day] = got
    live_keys = {(d, s) for d, c in picks.items() for s, _ in c}
    bk = keys(bt_all)
    print(f"\n-- A. qualified signals before slot limits: backtest {len(bk)}, live code {len(live_keys)}, in both {len(bk & live_keys)}, "
          f"backtest only {len(bk - live_keys)}, live only {len(live_keys - bk)}")
    for nm, S in (("backtest only", bk - live_keys), ("live only", live_keys - bk)):
        for d, s in sorted(S)[:40]: print("  ", nm, d, s)

    # ranking order on days with more than one candidate
    bt_day = {}
    for t in bt_all: bt_day.setdefault(t["t"], []).append(t)
    multi = same = top4 = 0; crowded = 0
    for d, c in picks.items():
        if len(c) < 2 or d not in bt_day: continue
        a = [s for s, _ in c]; b = [t["sym"] for t in sorted(bt_day[d], key=lambda x: -x["score"])]
        multi += 1; same += a == b
        if len(c) > 4: crowded += 1; top4 += set(a[:4]) == set(b[:4])
    print(f"-- B. same order on {same} of {multi} multi-candidate days; same top 4 on {top4} of {crowded} days with more than 4")

    # tilt: live computes dispersion on the scan universe, the backtest on every cached symbol
    ones = [dict(t, pnl_pct=1.0, R=1.0) for d in picks for t in [{"t": d}]]
    champ_mult = {t["t"]: t["pnl_pct"] for t in challenger.stack3cap(ones)}
    diff = [(d, picks[d][0][1], champ_mult[d]) for d in sorted(picks) if abs(picks[d][0][1] - champ_mult[d]) > 0.002]
    print(f"-- C. size tilt differs on {len(diff)} of {len(picks)} signal days; mean live {statistics.mean(c[0][1] for c in picks.values()):.3f}, "
          f"mean backtest {statistics.mean(champ_mult[d] for d in picks):.3f}")
    for d, a, b in diff[:12]: print(f"   {d} live x{a} backtest x{b:.3f}")

    # time stop around holidays and the 8-ATR take-profit
    pairs = [(d, s) for d, c in picks.items() for s, _ in c]
    shorter = [(d, s) for d, s in pairs if weekday_hold(AS[s]["t"], AS[s]["ix"][d]) != 7]
    def changed(**kw):
        n, delta = 0, []
        for d, s in pairs:
            A = AS[s]; i = A["ix"][d]
            a = sim_live(A, i, hold=7, take=None)
            b = sim_live(A, i, hold=weekday_hold(A["t"], i) if kw.get("weekdays") else 7, take=kw.get("take"))
            if abs(a["pnl_pct"] - b["pnl_pct"]) > 1e-9: n += 1; delta.append(b["pnl_pct"] - a["pnl_pct"])
        return n, round(sum(delta), 1)
    print(f"-- D. live time stop shorter than 7 sessions for {len(shorter)} of {len(pairs)} signals; outcome changed (count, sum of trade % points): "
          f"time stop {changed(weekdays=True)}, 8-ATR take-profit {changed(take=8.0)}")

    print("\n-- E. portfolio, 10% x 12, 4/day (tilted rows: PF size-weighted)")
    champ = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    res = {}
    for nm, T in (("CHAMPION backtest (tilted)", champ),
                  ("live code: signals + order + tilt", build(AS, picks)),
                  ("  + weekday time stop", build(AS, picks, weekdays=True)),
                  ("  + 8-ATR take-profit (AS LIVE)", build(AS, picks, weekdays=True, take=8.0)),
                  ("  as live, backtest tilt", build(AS, picks, weekdays=True, take=8.0, tilt="champ", champ_mult=champ_mult)),
                  ("backtest flat", flat),
                  ("AS LIVE flat", build(AS, picks, weekdays=True, take=8.0, tilt=None))):
        res[nm] = row(nm, T, challenger.DEF_PORT, cut)
    a, b = keys(res["CHAMPION backtest (tilted)"]["trades"]), keys(res["  + 8-ATR take-profit (AS LIVE)"]["trades"])
    print(f"portfolio trades: backtest {len(a)}, as live {len(b)}, shared {len(a & b)}")

if __name__ == "__main__":
    main()
