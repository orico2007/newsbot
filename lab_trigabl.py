"""Lab run 97 (2026-11-29): TRIGGER ABLATION of the live mean-reversion setup. The RSI(2) rules A/E/F were chosen before the
breadth, vol60 and regression-z filters existed. Which of them still matter, and could a looser trigger give more trades under
those filters? Own idea. Backtest only."""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim, trend_ok
from sweep2 import trig2, extra_ok
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

LIVE_RULES = {"A": ("r2_5&ibs_0.25", "atrpct4"), "E": ("r2_10&ext_1.5atr", "price15"), "F": ("r2_5", "nocrash")}

def fires(A, i, kind):
    """kind: 'none', 'ibs' (IBS<0.25), 'r2_N', or 'ABLE:<letters>' = union of live rules."""
    if kind.startswith("live:"):
        return any(trig2(A, i, "long", LIVE_RULES[x][0]) and extra_ok(A, i, LIVE_RULES[x][1]) for x in kind[5:])
    if kind == "none": return True
    if kind == "ibs": return A["ibs"][i] < 0.25
    r2 = A["r2"][i]
    return r2 is not None and r2 < float(kind[3:])

def qualified(A, i, ctx, B, z=-1.5):
    """every live filter except the trigger: uptrend, SPY>200d, breadth, vol60, regression z."""
    d = A["t"][i]
    if B.get(d, (0, 0))[0] < .10 or not trend_ok(A, i, "long", "s50_200") or not challenger.gate2(ctx, d, "long", "spy200"): return False
    v = challenger.vol60(A, i)
    return v is not None and v >= 1.75 and zreg(A, i, 20) < z

def trades(AS, ctx, B, F, kind, z=-1.5, cooldown=3):
    """filters first, then a 3-bar per-symbol cooldown, so every trigger is treated alike (live has no pre-filter cooldown)."""
    out = []
    for sym, A in AS.items():
        cd = 0
        for i in range(205, len(A["c"]) - 2):
            if i < cd or not fires(A, i, kind) or not qualified(A, i, ctx, B, z): continue
            r = sim(A, i, "long", 4.0, "prevhl", 7)
            if r:
                r.update(sym=sym, t_exit=r["te"], side="long", rule=kind, score=-F.get((sym, A["t"][i]), {}).get("m3", 0))
                out.append(r); cd = i + cooldown
    return out

def dedupe_priority(primary, extra):
    """union where primary signals win same-day ties: their score is lifted above every extra signal."""
    keys = {(t["sym"], t["t"]) for t in primary}
    return [dict(t, score=t["score"] + 1000) for t in primary] + [t for t in extra if (t["sym"], t["t"]) not in keys]

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    B = breadth_series(AS); F = feats(AS)
    from lab_smallacct import live_trades
    ref = live_trades(AS, ctx)
    print("data through", last)
    def show(name, T):
        P = row(name, T, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            row(f"   {lbl}", [x for x in T if a <= x["t"][:4] <= b], kw, cut)
        return P
    show("REF documented (cooldown before filters)", ref)
    base = trades(AS, ctx, B, F, "live:AEF")
    show("V0 live A+E+F (filters first)", base)
    print("--- looser / replaced triggers")
    V = {}
    for nm, k in [("V1 no trigger (filters only)", "none"), ("V2 IBS<0.25 only", "ibs"), ("V3 RSI2<10, no extras", "r2_10"),
                  ("V4 RSI2<15", "r2_15"), ("V5 RSI2<25", "r2_25")]:
        V[nm] = trades(AS, ctx, B, F, k); show(nm, V[nm])
    V["V6 no trigger, zreg<-2.0"] = trades(AS, ctx, B, F, "none", z=-2.0); show("V6 no trigger, zreg<-2.0", V["V6 no trigger, zreg<-2.0"])
    for nm in ("V2 IBS<0.25 only", "V3 RSI2<10, no extras", "V4 RSI2<15"):
        show("V0 first, then " + nm.split(" ", 1)[1], dedupe_priority(base, V[nm]))
    print("--- rule ablation")
    for k in ("A", "E", "F", "EF", "AF", "AE"):
        show(f"only {k}", trades(AS, ctx, B, F, "live:" + k))
    print("--- what looser triggers ADD: signals that are not on a live-rule day")
    bk = {(t["sym"], t["t"]) for t in base}
    for nm, T in V.items():
        X = [t for t in T if (t["sym"], t["t"]) not in bk]
        if X: show("extra only: " + nm, X)
