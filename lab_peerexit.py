"""Lab run 238 (2026-12-16): PEER / WASHOUT EXITS for the champion's dips (own idea; grep of the log for peer-based or
breadth-based exits found none; run 22 used only SPY's state). The entry asks for a market washout (breadth) and ranks by
weak sector peers, so should the exit act when that reason is gone, or wait while it lasts?
Rules fixed before the first run. The live exit (close > prior high), 4 ATR stop and 7-session limit stay; then:
  X1 also exit at the first close where the sector peers' mean 3d return > 0
  X2 also exit at the first close where the peers' mean close is >= 2% above its level on the entry day
  X3 / X4 also exit at the first close where the universe share of RSI2<10 is < 5% / < 2% (washout over)
  W1 ignore the live exit signal while that share is still >= 10% (wait for the washout to end)
Controls: time limit 3 and 4 sessions (an earlier exit with no market information).
Pick on 2021-23 PF, confirm 2024-25, 2026 not used for any choice. Backtest only. Usage: python3 lab_peerexit.py"""
import datetime
import lab, sweep, challenger, market, lab_breadth
import portfolio_test as PT
import lab_filteraudit as FA
from sweep import SLIP
from lab_52wh import row
from lab_sector import feats

def sim(A, i, stop_k, hold, extra=None, wait=None):
    """Champion trade with an extra OR exit (extra(j)) or a veto on the live exit (wait(j)); stop keeps priority."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; atr = A["atr"][i]
    if not atr: return None
    entry = c[i] * (1 + SLIP / 100); stop = entry - stop_k * atr
    last = min(len(c) - 1, i + hold)
    if last <= i: return None
    px, jx = None, last
    for j in range(i + 1, last + 1):
        if o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if c[j] > h[j - 1] and not (wait and wait(j)): px, jx = c[j], j; break
        if extra and extra(j): px, jx = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "te": A["t"][jx], "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": jx - i}

def peer_index(AS):
    """sym -> (peer symbols, {sym: {date: bar index}})"""
    ix = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    sec = {}
    for s in AS: sec.setdefault(market.SECTOR_OF.get(s), []).append(s)
    return {s: [p for p in sec[market.SECTOR_OF.get(s)] if p != s] for s in AS}, ix

def peer_gain(AS, peers, ix, d0, d):
    """mean peer close-to-close return (%) from date d0 to date d, or None with fewer than 2 peers."""
    r = [AS[p]["c"][ix[p][d]] / AS[p]["c"][ix[p][d0]] - 1 for p in peers if d0 in ix[p] and d in ix[p]]
    return sum(r) / len(r) * 100 if len(r) >= 2 else None

def variant(AS, raw, name, ctxf, stop=4.0, hold=7):
    """trade list of the live signals under one exit variant (same filters as FA.build)."""
    F, B, PE, IX = ctxf; out = []
    for s in raw:
        if not FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"]): continue
        sym, i, A = s["sym"], s["i"], AS[s["sym"]]; t = A["t"]
        br = lambda j: B.get(t[j][:10], (0, 0))[0]
        kw = {}; h = hold
        if name == "X1 peers 3d>0":
            kw["extra"] = lambda j: F.get((sym, t[j]), {}).get("m3", -1) > 0
        elif name == "X2 peers +2% since entry":
            kw["extra"] = lambda j: (peer_gain(AS, PE[sym], IX, t[i], t[j]) or 0) >= 2
        elif name == "X3 breadth<5%": kw["extra"] = lambda j: br(j) < .05
        elif name == "X4 breadth<2%": kw["extra"] = lambda j: br(j) < .02
        elif name == "W1 wait while breadth>=10%": kw["wait"] = lambda j: br(j) >= .10
        elif name == "C3 hold 3 (control)": h = 3
        elif name == "C4 hold 4 (control)": h = 4
        r = sim(A, i, stop, h, **kw)
        if r: out.append(dict(r, sym=sym, t_exit=r["te"], side="long", score=s["score"]))
    return out

NAMES = ["E0 live exit", "X1 peers 3d>0", "X2 peers +2% since entry", "X3 breadth<5%", "X4 breadth<2%",
         "W1 wait while breadth>=10%", "C3 hold 3 (control)", "C4 hold 4 (control)"]

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    B = lab_breadth.breadth_series(AS); F = feats(AS); PE, IX = peer_index(AS)
    raw = FA.raw_signals(AS, ctx, B, F)
    V = {n: variant(AS, raw, n, (F, B, PE, IX)) for n in NAMES}
    print("data through", last, "| live signals", len(V[NAMES[0]]), "| E0 matches FA.build:",
          [round(t["pnl_pct"], 6) for t in V[NAMES[0]]] == [round(t["pnl_pct"], 6) for t in FA.build(AS, raw)])
    T = {n: challenger.stack3cap(v) for n, v in V.items()}
    for n in NAMES:
        ch = [(a, b) for a, b in zip(V[NAMES[0]], V[n]) if a["te"] != b["te"] and a["t"][:4] <= "2025"]
        avg = lambda x: sum(x) / len(x) if x else 0
        a21 = [t for t in V[n] if t["t"][:4] <= "2025"]
        print(f"{n}: 2021-25 changed {len(ch)}; on those avg {avg([a['pnl_pct'] for a,_ in ch]):+.2f}% -> {avg([b['pnl_pct'] for _,b in ch]):+.2f}%; "
              f"avg bars held {avg([t['held'] for t in a21]):.2f}")
    for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("all", "2000", "2099")):
        print("==", lbl)
        for n in NAMES:
            row(n, [t for t in T[n] if a <= t["t"][:4] <= b], kw, cut)
    print("variants tried: 4 early-exit + 1 wait = 5, plus 2 time controls (run238)")
