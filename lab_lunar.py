"""Lab run 248 (2026-12-18): LUNAR CYCLE as a calendar conditioner of the champion's dips (web idea: Yuan, Zheng & Zhu 2006
"Are investors moonstruck?" - returns are higher around new moon than full moon; grep of the log for lunar found nothing).
Moon age (days since new moon) is computed from the synodic month 29.530588853 d from the new moon of 2000-01-06 18:14 UTC; it
depends only on the date, so there is no look-ahead. 4 skip rules (keep only signals near new / near full half-cycle, waxing / waning),
pick on 2021-23 portfolio PF, confirm 2024-25, then a 1.25x/0.75x tilt clipped with the live tilt. 2026 sealed.
Usage: python3 lab_lunar.py"""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_retrace import tilt

SYN = 29.530588853
EPOCH = datetime.datetime(2000, 1, 6, 18, 14)

def moon_age(date):
    """days since the last new moon at the 16:00 New York close (about 21:00 UTC) of `date` (ISO string or date)."""
    d = datetime.date.fromisoformat(date[:10]) if isinstance(date, str) else date
    dt = datetime.datetime(d.year, d.month, d.day, 21, 0)
    return ((dt - EPOCH).total_seconds() / 86400.0) % SYN

def near_new(age, half=SYN / 4):
    """True if within `half` days of a new moon (either side)."""
    return age <= half or age >= SYN - half

def waxing(age): return age < SYN / 2

def pf(x):
    g = sum(v for v in x if v > 0); b = -sum(v for v in x if v < 0)
    return g / b if b else 99.0

def main():
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    F, T = [], []
    for f, t in zip(flat, tl):
        if not "2021" <= t["t"][:4] <= "2025": continue
        F.append(f); T.append(dict(t, _flat=f["pnl_pct"], _age=moon_age(t["t"])))
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| champion signals 2021-25:", len(T))
    row("CHAMPION (tilted) 2021-25", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = [("near new moon half", lambda t: near_new(t["_age"])), ("near full moon half", lambda t: not near_new(t["_age"])),
             ("waxing", lambda t: waxing(t["_age"])), ("waning", lambda t: not waxing(t["_age"]))]
    E = {}
    for nm, k in RULES:
        U = [t for t in T if k(t)]; x = [t["_flat"] for t in U]
        print(f"  {nm}: per signal flat n={len(x)} avg={statistics.mean(x):+.2f}% PF={pf(x):.2f}")
        P = row("early " + nm, [t for t in U if early(t)], kw, cut); E[nm] = P["pf_pct"] if P["n"] >= 30 else 0
        row("late  " + nm, [t for t in U if late(t)], kw, cut)
        row("full  " + nm, U, kw, cut)
    # finer look: PF per signal by quarter of the cycle
    for q in range(4):
        x = [t["_flat"] for t in T if int(t["_age"] // (SYN / 4)) == q]
        print(f"  cycle quarter {q} (age {q * SYN / 4:.1f}-{(q + 1) * SYN / 4:.1f}d): n={len(x)} avg={statistics.mean(x):+.2f}% PF={pf(x):.2f}")
    pick = max(E, key=E.get); k = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, k)
    row("TILT 1.25/0.75 on early pick", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    rng = random.Random(248); n = sum(bool(k(t)) for t in T); full = pf([t["_flat"] for t in T if k(t)])
    draws = [pf([t["_flat"] for t in rng.sample(T, n)]) for _ in range(2000)]
    print(f"random-subset null for the pick (flat): PF {full:.2f} beats {100 * sum(d < full for d in draws) / len(draws):.0f}% of {n}-signal subsets")
    print("variants tried: 4 skip rules + 1 tilt = 5 (run 248)")

if __name__ == "__main__":
    main()
