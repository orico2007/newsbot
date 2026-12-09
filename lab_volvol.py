"""Lab run 175 (2026-12-09): VOLATILITY OF VOLATILITY of the stock and of SPY before the signal, as skip filter / size tilt
of the live champion (own idea; no vol-of-vol feature in the log: runs 8/9/12/29/65/87 used vol LEVELS or short/long vol
RATIOS, never how unstable the volatility itself has been). Hypothesis: a stock whose volatility is stable has a well-defined
"normal" range, so a statistically deep dip (zreg20 < -1.5) is a genuine overreaction that reverts; a stock whose volatility
jumps around (news-driven, regime shifts) has dips that carry information. Same logic at the market level (SPY vol-of-vol as a
VVIX-like proxy: unstable market volatility = stress).
Features at signal bar i (all known at the close, signal day EXCLUDED):
  vov   = coefficient of variation (stdev / mean) of the stock's rolling 20-session return stdev, sampled at the 100 window ends
          i-100..i-1 (needs 120 prior returns)
  svov  = the same for SPY on the signal date
Pre-registered: 4 skip rules (skip low / high tercile of vov and svov) picked on 2021-23 PF of the tilted champion,
confirmed on 2024-25; the early pick then tried as a 1.25x/0.75x size tilt multiplied into the live tilt, clipped 0.5-1.5x.
2026 not used for the choice. Backtest only; no live behavior."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def sd(x):
    n = len(x)
    if n < 2: return None
    m = sum(x) / n
    return (sum((a - m) ** 2 for a in x) / (n - 1)) ** .5

def volvol(c, i, win=20, n=100):
    """CV of rolling `win`-return stdev at window ends i-n..i-1 (signal bar i excluded), or None."""
    if i is None or i - n - win < 1: return None
    r = [c[k] / c[k - 1] - 1 for k in range(i - n - win + 1, i)]  # returns of bars i-n-win+1 .. i-1
    vols = [sd(r[j - win + 1:j + 1]) for j in range(win - 1, len(r))]
    if len(vols) != n or any(v is None for v in vols): return None
    m = sum(vols) / n
    return None if m <= 0 else sd(vols) / m

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    SC = [b["c"] for b in spy]; SPI = {b["t"][:10]: k for k, b in enumerate(spy)}
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        A = AS[t["sym"]]; i = IX[t["sym"]].get(t["t"][:10])
        v = volvol(A["c"], i); s = volvol(SC, SPI.get(t["t"][:10]))
        if v is None or s is None: continue
        F.append(f); T.append(dict(t, _v=v, _s=s))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    a = sorted(t["_v"] for t in T); b = sorted(t["_s"] for t in T)
    a1, a2 = a[len(a) // 3], a[2 * len(a) // 3]; b1, b2 = b[len(b) // 3], b[2 * len(b) // 3]
    print(f"vov terciles {a1:.3f}/{a2:.3f} (median {a[len(a)//2]:.3f}); SPY vov terciles {b1:.3f}/{b2:.3f}")
    for nm, keep in (("vov low third", lambda t: t["_v"] <= a1), ("vov mid", lambda t: a1 < t["_v"] <= a2),
                     ("vov high third", lambda t: t["_v"] > a2), ("SPY vov low third", lambda t: t["_s"] <= b1),
                     ("SPY vov mid", lambda t: b1 < t["_s"] <= b2), ("SPY vov high third", lambda t: t["_s"] > b2)):
        row("  bucket " + nm, [t for t in T if keep(t)], kw, cut)
    RULES = [("skip low vov (low third)", lambda t: t["_v"] > a1),
             ("skip high vov (high third)", lambda t: t["_v"] <= a2),
             ("skip low SPY vov (low third)", lambda t: t["_s"] > b1),
             ("skip high SPY vov (high third)", lambda t: t["_s"] <= b2)]
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    E = {}
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    for nm, keep in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and keep(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and keep(t)], kw, cut)
        row("full  " + nm, [t for t in T if keep(t)], kw, cut)
    pick = max(E, key=E.get); keep = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, keep)
    row("TILT 1.25/0.75 on early pick (clipped with live tilt)", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 4 skip rules + 1 tilt = 5 (run175)")
