"""Lab run 171 (2026-12-08): SHAPE of the pullback as conditioner / size tilt of the live champion (own idea; no retracement,
swing-low or days-since-high feature in the log). Features at the signal bar i (all known at the signal close):
  retrace  = (H20 - close) / (H20 - Lpre): H20 = highest high of the last 20 sessions (bar kh), Lpre = lowest low of the 40
             sessions before kh (the rally's base). 0 = no give-back, 1 = whole rally given back, > 1 = below the base.
  age      = i - kh, sessions since that 20d high (how old the pullback is).
  broke    = the signal-day low undercut the lowest low of sessions i-30..i-6 (the swing low before the pullback).
Pre-registered: 6 skip rules (skip low/high tercile of retrace and age, skip broke / skip not-broke) picked on 2021-23 PF of the
tilted champion, confirmed on 2024-25; the early pick is then also tried as a 1.25x/0.75x size tilt multiplied into the live tilt
and clipped to 0.5-1.5x. 2026 not used for the choice. Backtest only; no live behavior."""
import datetime
import lab, sweep, challenger
from lab_52wh import row

def shape(A, i):
    """(retrace, age, broke) at bar i, or None if history is too short or the rally has no range."""
    h, l, c = A["h"], A["l"], A["c"]
    if i < 70: return None
    kh = max(range(i - 19, i + 1), key=lambda k: (h[k], k))
    lpre = min(l[kh - 40:kh])
    H = h[kh]
    if H - lpre <= 0: return None
    swing = min(l[i - 30:i - 5])
    return (H - c[i]) / (H - lpre), i - kh, l[i] < swing

def tilt(base_flat, base_tilt, flag):
    """multiply the live tilt by 1.25x where flag(t) else 0.75x, clip the product to 0.5-1.5x."""
    out = []
    for f, t in zip(base_flat, base_tilt):
        m0 = t["pnl_pct"] / f["pnl_pct"] if f["pnl_pct"] else 1.0
        m = min(1.5, max(0.5, m0 * (1.25 if flag(t) else 0.75)))
        out.append(dict(f, pnl_pct=f["pnl_pct"] * m, R=f.get("R", f["pnl_pct"]) * m))
    return out

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        i = IX[t["sym"]].get(t["t"][:10]); s = shape(AS[t["sym"]], i) if i is not None else None
        if s is None: continue
        F.append(f); T.append(dict(t, _rt=s[0], _age=s[1], _br=s[2]))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    rs = sorted(t["_rt"] for t in T); ag = sorted(t["_age"] for t in T)
    r1, r2 = rs[len(rs) // 3], rs[2 * len(rs) // 3]; a1, a2 = ag[len(ag) // 3], ag[2 * len(ag) // 3]
    print(f"retrace terciles {r1:.3f}/{r2:.3f}; age terciles {a1}/{a2}; broke share {sum(t['_br'] for t in T)/len(T):.2f}")
    RULES = [("skip shallow retrace (low third)", lambda t: t["_rt"] > r1),
             ("skip deep retrace (high third)", lambda t: t["_rt"] <= r2),
             ("skip young pullback (low third age)", lambda t: t["_age"] > a1),
             ("skip old pullback (high third age)", lambda t: t["_age"] <= a2),
             ("skip broke swing low", lambda t: not t["_br"]),
             ("skip held swing low", lambda t: t["_br"])]
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    for nm, keep in (("retrace low third", lambda t: t["_rt"] <= r1), ("retrace mid", lambda t: r1 < t["_rt"] <= r2),
                     ("retrace high third", lambda t: t["_rt"] > r2), ("age low third", lambda t: t["_age"] <= a1),
                     ("age mid", lambda t: a1 < t["_age"] <= a2), ("age high third", lambda t: t["_age"] > a2),
                     ("broke swing low", lambda t: t["_br"]), ("held swing low", lambda t: not t["_br"])):
        row("  bucket " + nm, [t for t in T if keep(t)], kw, cut)
    E = {}
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    for nm, keep in RULES:
        if not any(early(t) and keep(t) for t in T): print("empty:", nm); continue
        E[nm] = row("early " + nm, [t for t in T if early(t) and keep(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and keep(t)], kw, cut)
        row("full  " + nm, [t for t in T if keep(t)], kw, cut)
    pick = max(E, key=E.get); keep = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    row("TILT 1.25/0.75 on early pick (clipped with live tilt)", tilt(F, T, keep), kw, cut)
    # post hoc (chosen after seeing the full-period buckets; discount it): tilt toward the shallow-retrace third
    row("POST HOC tilt 1.25/0.75 if shallow retrace (low third)", tilt(F, T, lambda t: t["_rt"] <= r1), kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"POST HOC tilt shallow, {en}", [u for u, t in zip(tilt(F, T, lambda t: t["_rt"] <= r1), T) if f(t)], kw, cut)
    print("variants tried: 6 skip rules + 1 tilt + 1 post-hoc tilt = 8 (run171)")
