"""Lab run 234 (2026-12-16): ROOM TO THE FIRST EXIT TRIGGER as a conditioner and ranking key of the champion's dips (own idea;
grep for reward / upside to / distance to prior high found nothing). The live exit is the first close above the prior day's
high, so on day 1 the trade must clear the SIGNAL day's high. room = (signal-day high - close) / ATR14, known at the entry
close. Large room = a bigger first target that is also harder to reach.
Rules fixed before the first run (2026 sealed for every choice): 4 skip rules (skip lowest third / highest third / lowest
half / highest half), pick on 2021-23 PF, confirm 2024-25, then the pick as a 1.25x/0.75x tilt clipped with the live tilt;
2 ranking rules replacing weakest-peer rank when the slots bind (most room first, least room first). 7 variants.
Backtest only. Usage: python3 lab_room.py"""
import datetime, statistics
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def room(h, c, atr):
    """(high - close) / ATR of the signal bar, or None without a positive ATR."""
    return (h - c) / atr if atr and atr > 0 else None

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        A = AS[t["sym"]]; i = IX[t["sym"]][t["t"]]; v = room(A["h"][i], A["c"][i], A["atr"][i])
        if v is None: continue
        F.append(f); T.append(dict(t, _v=v))
    print("data through", last, "| trades with feature:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    a = sorted(t["_v"] for t in T); a1, a2 = a[len(a) // 3], a[2 * len(a) // 3]; med = a[len(a) // 2]
    print(f"room terciles {a1:.3f}/{a2:.3f} median {med:.3f} ATR")
    for nm, k in (("low third", lambda t: t["_v"] <= a1), ("mid", lambda t: a1 < t["_v"] <= a2), ("high third", lambda t: t["_v"] > a2)):
        B = [t for t in T if k(t)]
        row("  bucket " + nm, B, kw, cut)
        U = [u for u, t in zip(F, T) if k(t) and t["t"][:4] <= "2025"]
        print(f"      per signal 2021-25, flat size: n={len(U)} avg={statistics.mean(u['pnl_pct'] for u in U):+.2f}% "
              f"bars held={statistics.mean(u['held'] for u in U):.2f}")
    RULES = [("skip low third", lambda t: t["_v"] > a1), ("skip high third", lambda t: t["_v"] <= a2),
             ("skip low half", lambda t: t["_v"] > med), ("skip high half", lambda t: t["_v"] <= med)]
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    E = {}
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    for nm, k in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and k(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and k(t)], kw, cut)
        row("full  " + nm, [t for t in T if k(t)], kw, cut)
    pick = max(E, key=E.get); k = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, k)
    row("TILT 1.25/0.75 on early pick (clipped with live tilt)", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    for nm, sign in (("rank: most room first", 1), ("rank: least room first", -1)):
        R = [dict(t, score=sign * t["_v"]) for t in T]
        row(nm, R, kw, cut)
        for en, f in (("early", early), ("late", late)):
            row(f"  {nm}, {en}", [t for t in R if f(t)], kw, cut)
    print("variants tried: 4 skip rules + 1 tilt + 2 ranks = 7 (run234)")
