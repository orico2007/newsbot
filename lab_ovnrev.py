"""Lab run 180 (2026-12-09): overnight-intraday reversal (buy the biggest overnight losers at the OPEN, sell at the same day's CLOSE).
Web idea: Della Corte & Kosowski, "Market closure and short-term reversal" (sources in data/lab_log.md).
PRIMARY (fixed before the first run): single stocks; gap = open/prior close - 1; z = (gap - universe median gap that day) / std of the
stock's daily close returns over the 60 sessions ending the day before; signal z <= -1; up to 4 per day, lowest z first, 10% each;
buy at the open, sell at the close of the same day, 0.05% slip per side. Entries 2021-2025; 2026 sealed.
WARNING: the signal uses the very open it buys at, so every number here is an upper bound (see the log). Backtest only; no live behavior."""
import statistics
import lab, sweep, challenger, market
import portfolio_test as PT
import lab_sscore as SS

START, END = "2021-01-01", "2026-01-01"

def panel(raw):
    """per day: list of dicts for every stock with a prior close and 60 sessions of history (all fields except 'oc' are known at the open)."""
    spy = raw["SPY"]; sc = [x["c"] for x in spy]; sd = [x["t"][:10] for x in spy]
    up = {sd[i]: sc[i - 1] > sum(sc[i - 200:i]) / 200 for i in range(200, len(sd))}   # prior close vs its SMA200
    spyd = {sd[i]: (spy[i]["o"] / sc[i - 1] - 1, (spy[i]["c"] / spy[i]["o"] - 1) * 100) for i in range(1, len(sd))}
    days = {}
    for sym, rows in raw.items():
        if sym not in market.SECTOR_OF or sym in market.SECTORS or len(rows) < 260: continue
        c = [x["c"] for x in rows]
        r = [0.0] + [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
        for i in range(201, len(c)):
            d = rows[i]["t"][:10]; o = rows[i]["o"]
            sdv = statistics.pstdev(r[i - 60:i])
            if not sdv or not o or d not in up: continue
            dv = sum(rows[k]["v"] * rows[k]["c"] for k in range(i - 60, i)) / 60
            days.setdefault(d, []).append(dict(sym=sym, gap=o / c[i - 1] - 1, sd=sdv, up=c[i - 1] > sum(c[i - 200:i]) / 200,
                mup=up[d], dv=dv, oc=(c[i] / o - 1) * 100, open_low=o <= rows[i]["l"] * 1.0005, open_high=o >= rows[i]["h"] * 0.9995))
    return days, spyd

def trades(days, spyd, z=1.0, side="long", adj=True, trend=False, spygap=None, hedge=False, liq=None, slip=sweep.SLIP, start=START, end=END):
    out = []; sg = 1 if side == "long" else -1; k = slip / 100
    for d, L in sorted(days.items()):
        if not (start <= d < end): continue
        if spygap is not None and not (d in spyd and spyd[d][0] <= spygap): continue
        med = statistics.median(x["gap"] for x in L) if adj else 0.0
        mdv = statistics.median(x["dv"] for x in L)
        for x in L:
            zz = (x["gap"] - med) / x["sd"]
            if sg * zz > -z: continue
            if trend and not (x["up"] and x["mup"]): continue
            if liq == "hi" and x["dv"] < mdv: continue
            if liq == "lo" and x["dv"] >= mdv: continue
            o, cl = 1.0, 1.0 + x["oc"] / 100
            if sg > 0: pnl = ((cl * (1 - k)) / (o * (1 + k)) - 1) * 100
            else: pnl = ((o * (1 - k)) - cl * (1 + k)) / o * 100
            if hedge: pnl -= sg * spyd[d][1] + 2 * slip
            out.append(dict(sym=x["sym"], t=d, t_exit=d, held=0, pnl_pct=pnl, R=pnl, score=-sg * zz, open_low=x["open_low"], open_high=x["open_high"]))
    return out

def main():
    raw = lab.load_bars(); days, spyd = panel(raw); V = 0
    def r(nm, T, count=True):
        nonlocal V; V += count
        return SS.row(nm, T)
    T0 = trades(days, spyd)
    P = r("PRIMARY rel gap z<=-1, long, o->c", T0)
    r("deeper z<=-2", trades(days, spyd, z=2.0))
    r("raw gap (not market-adjusted)", trades(days, spyd, adj=False))
    r("with stock & SPY uptrend", trades(days, spyd, trend=True))
    r("only days SPY gaps <= -0.5%", trades(days, spyd, spygap=-0.005))
    r("hedged with SPY intraday short", trades(days, spyd, hedge=True))
    r("SHORT gap-ups z>=+1", trades(days, spyd, side="short"))
    print("-- diagnostics (cost and data-quality checks, not new candidates)")
    for s in (0.0, 0.10, 0.20, 0.30):
        r(f"PRIMARY slip {s}%/side", trades(days, spyd, slip=s), False)
    r("PRIMARY, liquid half only", trades(days, spyd, liq="hi"), False)
    r("PRIMARY, less liquid half only", trades(days, spyd, liq="lo"), False)
    r("PRIMARY, picks whose open was NOT the day low", [t for t in T0 if not t["open_low"]], False)
    allx = [x for d, L in days.items() if START <= d < END for x in L]
    tk = P["trades"]
    print(f"open==day low: all stock-days {sum(x['open_low'] for x in allx)/len(allx):.1%}, taken picks {sum(t['open_low'] for t in tk)/len(tk):.1%}; "
          f"mean open->close all stock-days {statistics.mean(x['oc'] for x in allx):+.3f}%, taken picks {statistics.mean(t['pnl_pct'] for t in tk):+.3f}% net")
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = r("champion (tilted)", champ, False)
    r("shared slots: champion first + PRIMARY", [dict(t, score=t["score"] + 1000) for t in champ] + T0, False)
    cm = SS.monthly(C["trades"]); am = SS.monthly(tk); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = [cm.get(m, 0) for m in ms]; b = [am.get(m, 0) for m in ms]
    print("monthly corr champion vs sleeve:", round(statistics.correlation(a, b), 2), "| sum of monthly % champion", round(sum(a), 1), "sleeve", round(sum(b), 1),
          "| max DD of monthly sums: champion", round(SS.maxdd(a), 1), "combined", round(SS.maxdd([x + y for x, y in zip(a, b)]), 1))
    print("variants this run:", V)

if __name__ == "__main__":
    main()
