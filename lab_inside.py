"""Lab run 163 (2026-12-07): inside-day / volume-dry-up reversal after a pullback ("selling exhaustion") as a long-only sleeve
and its combination with the champion. PRIMARY (fixed before the first run): stock close > SMA200, SPY close > SPY SMA200, close[i] < close[i-3]
with >=2 down closes in the last 3 sessions, day i is an INSIDE day (high < prior high and low > prior low) and volume[i] < 0.7 x its 20d mean;
entry at the close of day i, exit at the first close above the prior day's high or after 5 sessions; slip 0.05%/side; 10% x 12, 4/day;
entries 2021-2025, 2026 sealed. Backtest only."""
import statistics
import lab, sweep, challenger
import lab_sscore as SS
import portfolio_test as PT

START, END = "2021-01-01", "2026-01-01"

def trades(raw, inside=True, vol=0.7, hold=5, spy_gate=True, pull=True, start=START, end=END, slip=sweep.SLIP, rank_low_vol=True):
    spy = raw["SPY"]; sc = {x["t"][:10]: x["c"] for x in spy}; sd = [x["t"][:10] for x in spy]
    s200 = {}
    for i in range(199, len(sd)): s200[sd[i]] = sc[sd[i]] > sum(sc[sd[k]] for k in range(i - 199, i + 1)) / 200
    out = []
    for sym, rows in raw.items():
        if sym == "SPY" or len(rows) < 400 or sym not in SS.market.SECTOR_OF: continue
        t = [x["t"][:10] for x in rows]; c = [x["c"] for x in rows]; h = [x["h"] for x in rows]; l = [x["l"] for x in rows]; v = [x.get("v", 0) for x in rows]
        i, n = 200, len(t)
        while i < n - 1:
            d = t[i]
            if not (start <= d < end): i += 1; continue
            if spy_gate and not s200.get(d): i += 1; continue
            if not c[i] > sum(c[i - 199:i + 1]) / 200: i += 1; continue
            if pull and not (c[i] < c[i - 3] and sum(1 for k in (0, 1, 2) if c[i - k] < c[i - k - 1]) >= 2): i += 1; continue
            if inside and not (h[i] < h[i - 1] and l[i] > l[i - 1]): i += 1; continue
            av = sum(v[i - 20:i]) / 20
            if vol and not (av > 0 and v[i] < vol * av): i += 1; continue
            j = i
            while j < n - 1 and j - i < hold:
                j += 1
                if c[j] > h[j - 1]: break
            k = slip / 100
            pnl = ((c[j] * (1 - k)) / (c[i] * (1 + k)) - 1) * 100
            out.append(dict(sym=sym, t=d, t_exit=t[j], held=j - i, pnl_pct=pnl, R=pnl, score=(v[i] / av if av else 9) * -1))
            i = j + 1
    return out

if __name__ == "__main__":
    raw = lab.load_bars(); V = 0
    def r(nm, T):
        global V; V += 1
        return SS.row(nm, T)
    P = r("PRIMARY inside+vol<0.7+pullback", trades(raw))
    r("no volume condition", trades(raw, vol=None))
    r("volume dry-up only (no inside day)", trades(raw, inside=False))
    r("inside day only (no volume, pullback kept)", trades(raw, vol=None))
    r("vol<0.5", trades(raw, vol=0.5))
    r("hold 3", trades(raw, hold=3)); r("hold 8", trades(raw, hold=8))
    r("no SPY gate", trades(raw, spy_gate=False))
    T0 = trades(raw)
    print("avg % per signal:", round(statistics.mean(t["pnl_pct"] for t in T0), 3), "n", len(T0))
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = r("champion (tilted)", champ)
    comb = [dict(t, score=t["score"] + 1000) for t in champ]
    r("champion + inside-day sleeve", comb + T0)
    cm = SS.monthly(C["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = SS.monthly(SS.take(T0)["trades"])
    print("monthly corr champion vs sleeve:", round(statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]), 2))
    print("variants this run:", V)
