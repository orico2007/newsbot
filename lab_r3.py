"""Lab run 166 (2026-12-08): Larry Connors' "R3" RSI(2) rule on single stocks, as a long-only sleeve and combined with the champion.
Web idea (rules from https://www.whselfinvest.de/en/trading-platform/free-trading-strategies/tradingsystem/81-r3-larry-connors ;
also tested on ETFs at https://quantifiedstrategies.substack.com/p/larry-connors-r3-strategy-it-still-795 , paywalled).
PRIMARY (fixed before the first run): stock close > its SMA200, SPY close > SPY SMA200, Wilder RSI(2) fell 3 days in a row
(rsi[i] < rsi[i-1] < rsi[i-2] < rsi[i-3]... the published 'falls three days in a row', i.e. three consecutive declines), RSI(2) on the
first day of the drop (i-2) < 60, RSI(2)[i] < 10; buy at the close of day i; exit at the first close with RSI(2) > 70, or after 10 sessions
(cap added: the published rule has none); no stop (published); slip 0.05%/side; 10% x 12, 4/day, lowest RSI first;
entries 2021-2025, 2026 sealed. Backtest only."""
import statistics
import lab, sweep, challenger
import lab_sscore as SS
import lab_breadth
import portfolio_test as PT

START, END = "2021-01-01", "2026-01-01"

def rsi2(c):
    out = [None] * len(c); g = l = 0.0
    for i in range(1, len(c)):
        d = c[i] - c[i - 1]; up, dn = max(d, 0), max(-d, 0)
        if i <= 2: g += up / 2; l += dn / 2
        else: g = (g + up) / 2; l = (l + dn) / 2
        if i >= 2: out[i] = 100.0 if l == 0 else 100 - 100 / (1 + g / l)
    return out

def vol60(c, i):
    if i < 61: return None
    r = [c[j] / c[j - 1] - 1 for j in range(i - 59, i + 1)]; m = sum(r) / 60
    return (sum((x - m) ** 2 for x in r) / 59) ** 0.5 * 100

def trades(raw, first=60, last=10, exit_rsi=70, cap=10, stop_atr=None, spy_gate=True, minvol=None, breadth=None, BR=None,
           start=START, end=END, slip=sweep.SLIP, drops=3):
    spy = raw["SPY"]; sc = [x["c"] for x in spy]; sd = [x["t"][:10] for x in spy]
    s200 = {sd[i]: sc[i] > sum(sc[i - 199:i + 1]) / 200 for i in range(199, len(sd))}
    out = []
    for sym, rows in raw.items():
        if sym == "SPY" or len(rows) < 400 or sym not in SS.market.SECTOR_OF: continue
        t = [x["t"][:10] for x in rows]; c = [x["c"] for x in rows]; h = [x["h"] for x in rows]; l = [x["l"] for x in rows]
        R = rsi2(c); n = len(t); i = 205
        while i < n - 1:
            d = t[i]
            ok = start <= d < end and (not spy_gate or s200.get(d)) and c[i] > sum(c[i - 199:i + 1]) / 200
            ok = ok and R[i] is not None and R[i] < last and all(R[i - k] < R[i - k - 1] for k in range(drops)) and R[i - drops + 1] < first
            if ok and minvol: v = vol60(c, i); ok = v is not None and v >= minvol
            if ok and breadth: ok = BR.get(d, (0, 0))[0] >= breadth
            if not ok: i += 1; continue
            atr = sum(max(h[k], c[k - 1]) - min(l[k], c[k - 1]) for k in range(i - 13, i + 1)) / 14
            stop = c[i] - stop_atr * atr if stop_atr else None
            k = slip / 100; j = i; px = None
            while j < n - 1 and j - i < cap:
                j += 1
                if stop and l[j] <= stop: px = min(stop, rows[j]["o"]); break
                if R[j] > exit_rsi: break
            px = px if px is not None else c[j]
            pnl = ((px * (1 - k)) / (c[i] * (1 + k)) - 1) * 100
            out.append(dict(sym=sym, t=d, t_exit=t[j], held=j - i, pnl_pct=pnl, R=pnl, score=-R[i]))
            i = j + 1
    return out

if __name__ == "__main__":
    raw = lab.load_bars(); V = 0
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    BR = {d[:10]: v for d, v in lab_breadth.breadth_series(AS).items()}
    def r(nm, T):
        global V; V += 1
        return SS.row(nm, T)
    T0 = trades(raw)
    P = r("PRIMARY R3 (rsi<60 start, 3 drops, <10, exit>70, cap10)", T0)
    r("exit RSI2>50", trades(raw, exit_rsi=50))
    r("cap 5 sessions", trades(raw, cap=5))
    r("stop 4 ATR", trades(raw, stop_atr=4.0))
    r("no SPY gate", trades(raw, spy_gate=False))
    r("+ vol60>=1.75%", trades(raw, minvol=1.75))
    r("+ breadth>=10%", trades(raw, breadth=0.10, BR=BR))
    r("+ vol60>=1.75% + breadth>=10%", trades(raw, minvol=1.75, breadth=0.10, BR=BR))
    r("RSI<5 (deeper)", trades(raw, last=5))
    print("avg % per signal (PRIMARY):", round(statistics.mean(t["pnl_pct"] for t in T0), 3), "n", len(T0))
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = r("champion (tilted)", champ)
    comb = [dict(t, score=t["score"] + 1000) for t in champ]
    r("champion + R3 sleeve (champion first)", comb + T0)
    T1 = trades(raw, minvol=1.75, breadth=0.10, BR=BR)
    r("champion + R3 vol+breadth (champion first)", comb + T1)
    cs = {(t["sym"], t["t"][:10]) for t in champ}
    print("PRIMARY signals that are also champion signals:", sum((t["sym"], t["t"]) in cs for t in T0), "of", len(T0))
    cm = SS.monthly(C["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = SS.monthly(SS.take(T0)["trades"])
    print("monthly corr champion vs PRIMARY sleeve:", round(statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]), 2))
    print("variants this run:", V)
