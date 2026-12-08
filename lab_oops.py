"""Lab run 170 (2026-12-08): Larry Williams "Oops!" gap-reversal entry on single stocks, long only, as a sleeve and combined with the champion
(web idea; sources in data/lab_log.md). PRIMARY (fixed before the first run):
  setup known before the open: prior bar bearish (close[i-1] < open[i-1]), stock close[i-1] > its SMA200, SPY close[i-1] > SPY SMA200;
  trigger: day i opens BELOW the prior low (open[i] < low[i-1]) and later trades back up to it (high[i] >= low[i-1]);
  entry: buy stop at the prior low, fill = low[i-1] x (1 + slip) (a stop order can only fill worse, never better);
  exit: first later OPEN above the entry price (Williams' "bail at the first profitable open"), else at the close of session i+5;
  no stop (the published versions use a money stop / session close); slip 0.05%/side; 10% x 12, 4/day; rank = deeper gap (in ATR) first.
Entries 2021-2025 only; 2026 sealed. Backtest only; no live behavior."""
import statistics
import lab, sweep, challenger
import lab_sscore as SS

START, END = "2021-01-01", "2026-01-01"
EXITS = ("open", "close0", "champ")

def _atr(h, l, c, i, n=14):
    return sum(max(h[k] - l[k], abs(h[k] - c[k - 1]), abs(l[k] - c[k - 1])) for k in range(i - n + 1, i + 1)) / n

def signal(o, h, l, c, i, bear=True, min_gap_atr=0.0, atr=None):
    """True if day i is an Oops long trigger (uses only bars <= i-1 for the setup, day i open/high for the trigger)."""
    if not o[i] < l[i - 1]: return False
    if bear and not c[i - 1] < o[i - 1]: return False
    if min_gap_atr and not (atr and (l[i - 1] - o[i]) >= min_gap_atr * atr): return False
    return h[i] >= l[i - 1]

def exit_at(o, h, c, i, entry, mode="open", cap=5):
    """returns (j, exit_price). mode open: first open after day i above entry, else close of i+cap.
    close0: same-day close. champ: first close above the prior high, cap sessions (champion-style)."""
    n = len(c)
    if mode == "close0": return i, c[i]
    j = i
    while j < n - 1 and j - i < cap:
        j += 1
        if mode == "open" and o[j] > entry: return j, o[j]
        if mode == "champ" and c[j] > h[j - 1]: return j, c[j]
    return j, c[j]

def trades(raw, bear=True, spy_gate=True, trend=True, mode="open", cap=5, min_gap_atr=0.0, start=START, end=END, slip=sweep.SLIP):
    spy = raw["SPY"]; sc = [x["c"] for x in spy]; sd = [x["t"][:10] for x in spy]
    s200 = {}
    for i in range(200, len(sd)): s200[sd[i]] = sc[i - 1] > sum(sc[i - 200:i]) / 200   # yesterday's SPY close vs its SMA200
    k = slip / 100; out = []
    for sym, rows in raw.items():
        if sym == "SPY" or len(rows) < 400 or sym not in SS.market.SECTOR_OF: continue
        t = [x["t"][:10] for x in rows]; o = [x["o"] for x in rows]; h = [x["h"] for x in rows]; l = [x["l"] for x in rows]; c = [x["c"] for x in rows]
        i, n = 201, len(t)
        while i < n - 1:
            d = t[i]
            if not (start <= d < end): i += 1; continue
            if spy_gate and not s200.get(d): i += 1; continue
            if trend and not c[i - 1] > sum(c[i - 200:i]) / 200: i += 1; continue
            a = _atr(h, l, c, i - 1)
            if not signal(o, h, l, c, i, bear, min_gap_atr, a): i += 1; continue
            entry = l[i - 1]
            j, px = exit_at(o, h, c, i, entry, mode, cap)
            pnl = ((px * (1 - k)) / (entry * (1 + k)) - 1) * 100
            out.append(dict(sym=sym, t=d, t_exit=t[j], held=j - i, pnl_pct=pnl, R=pnl, score=(entry - o[i]) / a if a else 0))
            i = j + 1
    return out

def main():
    raw = lab.load_bars(); V = 0
    def r(nm, T):
        nonlocal V; V += 1
        return SS.row(nm, T)
    T0 = trades(raw)
    P = r("PRIMARY oops, first profitable open, cap 5", T0)
    r("exit same-day close (day trade)", trades(raw, mode="close0"))
    r("champion-style exit (close>prior high, cap 7)", trades(raw, mode="champ", cap=7))
    r("no bearish-prior-bar condition", trades(raw, bear=False))
    r("gap >= 0.5 ATR below prior low", trades(raw, min_gap_atr=0.5))
    r("no SPY gate", trades(raw, spy_gate=False))
    r("no SMA200 trend filter", trades(raw, trend=False))
    print("avg % per signal (PRIMARY, before slots):", round(statistics.mean(t["pnl_pct"] for t in T0), 3), "n", len(T0),
          "win", round(100 * sum(t["pnl_pct"] > 0 for t in T0) / len(T0), 1))
    AS, ctx = sweep.load_all(); import portfolio_test as PT; PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = r("champion (tilted)", champ)
    comb = [dict(t, score=t["score"] + 1000) for t in champ]
    r("champion + oops PRIMARY (champion first)", comb + T0)
    cm = SS.monthly(C["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = SS.monthly(SS.take(T0)["trades"])
    print("monthly corr champion vs sleeve:", round(statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]), 2))
    print("variants this run:", V)

def posthoc():
    """post-hoc robustness of the 'gap >= x ATR' row (picked after seeing results; counted in the run's variant total)."""
    raw = lab.load_bars(); V = 0
    def r(nm, T):
        nonlocal V; V += 1
        return SS.row(nm, T)
    for g in (0.25, 0.75, 1.0):
        r(f"gap >= {g} ATR", trades(raw, min_gap_atr=g))
    r("gap >= 0.5 ATR, champion-style exit", trades(raw, min_gap_atr=0.5, mode="champ", cap=7))
    r("gap >= 0.5 ATR, no SPY gate", trades(raw, min_gap_atr=0.5, spy_gate=False))
    G = trades(raw, min_gap_atr=0.5)
    AS, ctx = sweep.load_all(); import portfolio_test as PT; PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = SS.take(champ)
    r("champion + oops gap>=0.5ATR (champion first)", [dict(t, score=t["score"] + 1000) for t in champ] + G)
    cm = SS.monthly(C["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = SS.monthly(SS.take(G)["trades"])
    print("monthly corr champion vs gap>=0.5ATR sleeve:", round(statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]), 2))
    cs = {(t["sym"], t["t"][:10]) for t in champ}
    print("overlap with champion entries (same sym/day):", sum((t["sym"], t["t"]) in cs for t in G), "of", len(G))
    print("post-hoc variants:", V)

if __name__ == "__main__":
    import sys
    posthoc() if sys.argv[1:] == ["posthoc"] else main()
