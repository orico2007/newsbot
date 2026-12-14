"""Lab run 214: OUT-OF-PERIOD test of the two size rules waiting in challenger.py that need only closes: run 187 (size 1.25x from
the 2nd market washout session, else 0.75x; the current PROMOTE-CANDIDATE) and run 152 (size 1.25x if the stock's signal is
fresh, else 0.75x; watch item), on 498 S&P 500 stocks 1990-2015. Own idea. Audit, backtest only.
Data and proxy are run 208's (see lab_oos_sp500.py): python3 lab_washoos.py DATA   (DATA is not committed)
Both rules are frozen from their own runs. There is no live 3-flag tilt here (no OHLC or volume), so each rule is applied alone.
Fixed before the first run: a rule is CONFIRMED only if, on the unseen years (1995-2002 + 2008-2015), (a) flagged signals have a
higher average trade than unflagged ones in all 3 exit proxies, (b) that gap beats 90% of day-shuffled flags in at least 2, and
(c) the tilted portfolio has higher PF than the flat one in at least 3 of the 4 unseen periods on the primary proxy (max2)."""
import os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, research
import lab_oos as O
import lab_oos_sp500 as W
from lab_washage import washout_state

BREADTH, HI, LO = 0.10, 1.25, 0.75
MODES = ("max2", "half_atr", "sma5")

def ages(breadth, thr=BREADTH):
    """date -> consecutive washout sessions ending that day (0 = no washout); uses no later days."""
    days = sorted(breadth)
    return {d: s[0] for d, s in zip(days, washout_state([breadth[d] >= thr for d in days]))}

def fresh(A, i, n=2):
    """no E/F trigger on the n bars before i."""
    return not any(O.trigger(A, j) for j in range(max(200, i - n), i))

def tilt(T, flag, hi=HI, lo=LO):
    return [dict(t, pnl_pct=t["pnl_pct"] * (hi if t[flag] else lo), R=t["R"] * (hi if t[flag] else lo)) for t in T]

def gap(T, flag):
    """average trade of flagged minus unflagged signals (None if one side is empty)."""
    a = [t["pnl_pct"] for t in T if t[flag]]; b = [t["pnl_pct"] for t in T if not t[flag]]
    return statistics.mean(a) - statistics.mean(b) if a and b else None

def day_shuffle(T, flag, draws=1000, seed=214):
    """share of draws where flags moved between whole entry days give a gap at least as large as the real one.
    Each day keeps its trades together; a day takes another day's flag (all its trades)."""
    days = {}
    for t in T: days.setdefault(t["t"], []).append(t)
    keys = sorted(days); vals = [sum(x[flag] for x in days[k]) / len(days[k]) >= 0.5 for k in keys]
    real = gap(T, flag); rng = random.Random(seed); hit = 0
    for _ in range(draws):
        rng.shuffle(vals)
        a = [n for k, v in zip(keys, vals) if v for n in (x["pnl_pct"] for x in days[k])]
        b = [n for k, v in zip(keys, vals) if not v for n in (x["pnl_pct"] for x in days[k])]
        hit += bool(a and b) and statistics.mean(a) - statistics.mean(b) >= real
    return hit / draws

def episodes(age):
    """date -> first day of the washout episode it belongs to (washout days only)."""
    out, first = {}, None
    for d in sorted(age):
        if age[d] == 1: first = d
        if age[d]: out[d] = first
    return out

def episode_boot(T, flag, draws=2000, seed=214):
    """added after the first run (stricter than day_shuffle): resample whole washout episodes (key "ep"); 5th / 95th percentile of the gap."""
    by = {}
    for t in T: by.setdefault(t["ep"], []).append(t)
    keys = sorted(by); rng = random.Random(seed); G = []
    for _ in range(draws):
        g = gap([t for k in rng.choices(keys, k=len(keys)) for t in by[k]], flag)
        if g is not None: G.append(g)
    G.sort()
    return G[int(0.05 * len(G))], G[int(0.95 * len(G))], len(keys)

def pf(T): return research.stat(T)["pf_pct"] if T else None

def pooled(T): return [t for t in T if W.unseen(t)]

def annotate(raw, AS, age):
    ep = episodes(age)
    idx = {s: {d: i for i, d in enumerate(AS[s]["t"])} for s in {t["sym"] for t in raw}}
    return [dict(s, old=age[s["t"]] >= 2, age=age[s["t"]], ep=ep.get(s["t"], s["t"]), fresh=fresh(AS[s["sym"]], idx[s["sym"]][s["t"]])) for s in raw]

def control(k, AS, ctx):
    """does the close-only proxy show run 187's effect on the price cache 2021-25, where the OHLC answer is known?"""
    import lab
    spy = lab.load_bars()["SPY"]; gate = O.gate_map([b["t"][:10] for b in spy], [b["c"] for b in spy])
    P = {s: O.build(A["t"], A["c"], k) for s, A in AS.items() if len(A["c"]) > 260}
    age = ages(O.breadth_of(P))
    print("control: close-only proxy on the price cache, FULL filters, 2021-25")
    for mode in MODES:
        T = annotate([s for s in O.signals(P, gate, mode) if O.keep(s, O.FULL) and "2021" <= s["t"][:4] <= "2025"], P, age)
        for flag in ("old", "fresh"):
            a = [t for t in T if t[flag]]; b = [t for t in T if not t[flag]]
            print(f"  {mode:9} {flag:5}: on {O.line(a)} | off {O.line(b)}")

def report(mode, T):
    U = pooled(T)
    print(f"\n=== exit proxy {mode}: {len(T)} signals 1990-2015 with FULL filters, {len(U)} in unseen years")
    for flag, name in (("old", "age >= 2 (run 187)"), ("fresh", "fresh signal (run 152)")):
        a = [t for t in U if t[flag]]; b = [t for t in U if not t[flag]]
        print(f"  {name}\n    unseen: on {O.line(a)} | off {O.line(b)} | gap {gap(U, flag):+.2f} | shuffle p={day_shuffle(U, flag):.3f}")
        lo5, hi95, n_ep = episode_boot(U, flag)
        print(f"    episode bootstrap of the gap, 90%: [{lo5:+.2f}, {hi95:+.2f}] over {n_ep} episodes")
        print("    by period, gap (n on/off): " + " ".join(
            f"{n} {gap(x, flag) or float('nan'):+.2f} ({sum(t[flag] for t in x)}/{sum(not t[flag] for t in x)})"
            for n, x in ((n, O.span(T, a_, b_)) for n, a_, b_ in W.PERIODS)))
        years = sorted({t["t"][:4] for t in T}); g = [gap(O.span(T, y, y), flag) for y in years]; g = [x for x in g if x is not None]
        print(f"    years with a positive gap: {sum(x > 0 for x in g)}/{len(g)}")
        mean_w = statistics.mean(HI if t[flag] else LO for t in T)
        forms = (("flat", T), ("tilt 1.25/0.75", tilt(T, flag)), ("tilt, size-neutral", tilt(T, flag, HI / mean_w, LO / mean_w)),
                 ("skip unflagged", [t for t in T if t[flag]]))
        print(f"    avg size of the tilt {mean_w:.3f}")
        for nm, X in forms:
            P = O.taken(X); q = P["trades"]
            print(f"    {nm:20} unseen {O.line(pooled(q))} | all ret {P['ret_pct']:7} dd {P['mdd']:4} | PF " +
                  " ".join(f"{n}:{pf(O.span(q, a_, b_))}" for n, a_, b_ in W.PERIODS))
    print("  average trade by washout age, all 1990-2015 (n): " + " ".join(
        f"{lbl} {statistics.mean(v):+.2f} ({len(v)})" for lbl, v in (
            (lbl, [t["pnl_pct"] for t in T if lo <= t["age"] <= hi]) for lbl, lo, hi in (("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4-6", 4, 6), ("7+", 7, 10 ** 6))) if v))

def main(data):
    k, AS20, ctx = O.calibrate(); control(k, AS20, ctx)           # before the sector map is replaced
    closes, sectors, idates, ic = W.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)    # this process only
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic); peers = W.peer_scores(AS, sectors); age = ages(O.breadth_of(AS))
    days = [d for d in age if "1990" <= d[:4] <= "2015"]
    print(f"\n{len(AS)} stocks; washout days 1990-2015: {sum(age[d] > 0 for d in days)} of {len(days)}, episodes {sum(age[d] == 1 for d in days)}")
    for mode in MODES:
        raw = [dict(s, score=peers.get((s["sym"], s["t"]), -999)) for s in O.signals(AS, gate, mode)
               if s["t"] >= W.START and O.keep(s, O.FULL)]
        report(mode, annotate(raw, AS, age))

if __name__ == "__main__":
    main(sys.argv[1])
