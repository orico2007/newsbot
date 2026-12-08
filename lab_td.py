"""Lab run 172 (2026-12-08): Tom DeMark "TD Sequential" buy setup (9 consecutive closes below the close 4 bars earlier) on single
stocks, long only: as a sleeve, combined with the champion, and as a size tilt of the champion (web idea; sources in data/lab_log.md).
PRIMARY (fixed before the first run):
  count[i] = consecutive bars ending at i with close[k] < close[k-4]; buy setup completes when count[i] == 9 (only the 9th bar, not 10+);
  perfection: min(low[i], low[i-1]) <= min(low[i-2], low[i-3]); stock close[i] > its SMA200; SPY close[i] > SPY SMA200;
  entry at the close of bar i (slip 0.05%/side); exit champion-style: first close above the prior day's high, else close of i+7;
  no stop; 10% x 12, 4/day; rank = 9-bar drop in ATR14 (deeper first).
Tilt (fixed before the first run): champion size x1.25 if the TD count at the champion signal bar >= the median count of champion
signals (median computed from counts only, before any outcome), else x0.75, multiplied into the live tilt and clipped 0.5-1.5x.
Entries 2021-2025 only; 2026 sealed. Backtest only; no live behavior."""
import statistics
import lab, sweep, challenger
import lab_sscore as SS
from lab_oops import _atr, exit_at, START, END

def td_count(c):
    """count[i]: consecutive bars ending at i with close < close 4 bars earlier (0 if not)."""
    out = [0] * len(c)
    for i in range(4, len(c)):
        out[i] = out[i - 1] + 1 if c[i] < c[i - 4] else 0
    return out

def perfected(l, i):
    return min(l[i], l[i - 1]) <= min(l[i - 2], l[i - 3])

def trades(raw, n9=9, perfect=True, spy_gate=True, trend=True, cap=7, start=START, end=END, slip=sweep.SLIP):
    spy = raw["SPY"]; sc = [x["c"] for x in spy]; sd = [x["t"][:10] for x in spy]
    s200 = {sd[i]: sc[i] > sum(sc[i - 199:i + 1]) / 200 for i in range(200, len(sd))}
    k = slip / 100; out = []
    for sym, rows in raw.items():
        if sym == "SPY" or len(rows) < 400 or sym not in SS.market.SECTOR_OF: continue
        t = [x["t"][:10] for x in rows]; o = [x["o"] for x in rows]; h = [x["h"] for x in rows]; l = [x["l"] for x in rows]; c = [x["c"] for x in rows]
        cnt = td_count(c); i, n = 201, len(t)
        while i < n - 1:
            d = t[i]
            if not (start <= d < end) or cnt[i] != n9: i += 1; continue
            if spy_gate and not s200.get(d): i += 1; continue
            if trend and not c[i] > sum(c[i - 199:i + 1]) / 200: i += 1; continue
            if perfect and not perfected(l, i): i += 1; continue
            a = _atr(h, l, c, i)
            j, px = exit_at(o, h, c, i, c[i], "champ", cap)
            pnl = ((px * (1 - k)) / (c[i] * (1 + k)) - 1) * 100
            out.append(dict(sym=sym, t=d, t_exit=t[j], held=j - i, pnl_pct=pnl, R=pnl, score=(c[i - 9] - c[i]) / a if a else 0))
            i = j + 1
    return out

def main():
    raw = lab.load_bars(); V = 0
    def r(nm, T):
        nonlocal V; V += 1
        return SS.row(nm, T)
    T0 = trades(raw)
    r("PRIMARY TD9 perfected, trend+SPY, champ exit", T0)
    r("TD9 not required perfected", trades(raw, perfect=False))
    r("TD9 no stock SMA200 filter", trades(raw, trend=False))
    r("TD9 no SPY gate", trades(raw, spy_gate=False))
    r("TD count 7 (early) perfected", trades(raw, n9=7))
    r("TD count 13 consecutive (long run)", trades(raw, n9=13, perfect=False))
    allsig = trades(raw, cap=7)
    AS, ctx = sweep.load_all(); import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if START <= t["t"][:10] < END]
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = r("champion (tilted)", champ)
    r("champion + TD9 PRIMARY (champion first)", [dict(t, score=t["score"] + 1000) for t in champ] + T0)
    cm = SS.monthly(C["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = SS.monthly(SS.take(T0)["trades"])
    print("monthly corr champion vs TD9 sleeve:", round(statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]), 2))
    cs = {(t["sym"], t["t"][:10]) for t in champ}
    print("overlap TD9 with champion entries:", sum((t["sym"], t["t"]) in cs for t in T0), "of", len(T0))
    # tilt by TD count at the champion signal bar
    CNT = {s: dict(zip([d[:10] for d in A["t"]], td_count(A["c"]))) for s, A in AS.items()}
    cnts = [CNT[t["sym"]].get(t["t"][:10], 0) for t in champ]
    med = statistics.median(cnts)
    print("champion TD count at signal: median", med, "share>=9", round(sum(x >= 9 for x in cnts) / len(cnts), 3),
          "dist", {k: cnts.count(k) for k in sorted(set(cnts))})
    from lab_retrace import tilt
    flag = lambda t: CNT[t["sym"]].get(t["t"][:10], 0) >= med
    r(f"TILT 1.25/0.75 if TD count >= {med} (clipped)", tilt(flat, champ, flag))
    for nm, keep in ((f"bucket count >= {med}", flag), (f"bucket count < {med}", lambda t: not flag(t))):
        r("  " + nm, [t for t in champ if keep(t)])
    print("variants this run:", V)

if __name__ == "__main__":
    main()
