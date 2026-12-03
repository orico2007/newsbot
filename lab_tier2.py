"""Lab run 131 (2026-12-03): a SECOND, smaller-size tier for near-miss signals, to use the champion's idle cash. Own idea.
Tier 1 = the live setup (10% x tilt). Tier 2 = A/E/F signals with uptrend and SPY>200d that miss exactly ONE of the zreg /
vol60 / breadth filters, bought at a fraction of the size and ranked behind every tier-1 signal. Key control: the champion
alone, simply sized up to the same average exposure. 2026 sealed. Backtest only."""
import random, statistics
import lab, sweep, challenger, research
import portfolio_test as PT
from sweep import SLIP
from lab_breadth import breadth_series
from lab_sector import feats
import lab_filteraudit as FA

FULL = FA.LIVE
NEAR = {"z": -1.0, "vol": 1.25, "breadth": 0.05}   # bounded near-miss thresholds (run 99 neighbours)
END = "2026"

def failed(s):
    """names of the live conditioning filters a raw signal misses."""
    out = []
    if not s["z"] < FULL["z"]: out.append("z")
    if s["vol"] is None or s["vol"] < FULL["vol"]: out.append("vol")
    if s["breadth"] < FULL["breadth"]: out.append("breadth")
    return out

def is_near(s, name):
    if name == "z": return s["z"] < NEAR["z"]
    if name == "vol": return s["vol"] is not None and s["vol"] >= NEAR["vol"]
    return s["breadth"] >= NEAR["breadth"]

def tier(s, only=None, bounded=True):
    """1 = live signal, 2 = misses exactly one filter (optionally only filter `only`, optionally by a little), 0 = ignore."""
    if not (s["s5200"] and s["gate"]): return 0
    f = failed(s)
    if not f: return 1
    if len(f) != 1 or (only and f[0] != only) or (bounded and not is_near(s, f[0])): return 0
    return 2

def build(AS, picked, cache):
    out = []
    for s in picked:
        k = (s["sym"], s["i"])
        if k not in cache: cache[k] = sweep.sim(AS[s["sym"]], s["i"], "long", 4.0, "prevhl", 7)
        r = cache[k]
        if r and r["t"] < END: out.append(dict(r, sym=s["sym"], i=s["i"], t_exit=r["te"], side="long", score=s["score"]))
    return out

def book(T1, T2, frac, scale=1.0):
    """size-weighted trade list. T1 already carries the live tilt in `w`; tier 2 gets frac x base size, ranked after tier 1."""
    out = []
    for T, f, boost in ((T1, 1.0, 1000), (T2, frac, 0)):
        for t in T:
            w = t["w"] * f * scale if boost else f * scale
            out.append(dict(t, pnl_pct=t["raw"] * w, R=t["R0"] * w, w=w, tier=1 if boost else 2, score=t["score"] + boost))
    return out

def daily(AS, days, taken):
    """daily marked-to-market return and overnight invested fraction (10% x size weight per position)."""
    ret, inv = {d: 0.0 for d in days}, {d: 0.0 for d in days}
    for t in taken:
        A = AS[t["sym"]]; i = t["i"]; entry = A["c"][i] * (1 + SLIP / 100); prev = 0.0
        for k in range(i + 1, i + t["held"] + 1):
            d = A["t"][k]; cur = t["raw"] if k == i + t["held"] else (A["c"][k] / entry - 1) * 100
            if d in ret:
                ret[d] += 0.10 * t["w"] * (cur - prev) / 100; inv[d] += 0.10 * t["w"]
            prev = cur
    return ret, inv

def mtm(ret, inv):
    eq = peak = 1.0; dd = 0.0; v = []
    for d in sorted(ret):
        eq *= 1 + ret[d]; peak = max(peak, eq); dd = max(dd, 1 - eq / peak); v.append(ret[d])
    sd = statistics.pstdev(v)
    return dict(ret=(eq - 1) * 100, dd=dd * 100, sh=statistics.mean(v) / sd * 252 ** .5 if sd else 0,
                inv=statistics.mean(inv.values()) * 100, maxinv=max(inv.values()) * 100)

def evaluate(AS, days, T):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    st = lambda a, b: research.stat([t for t in tt if a <= t["t"][:4] <= b])["pf_pct"]
    M = mtm(*daily(AS, days, tt))
    return dict(P, M=M, early=st("2021", "2023"), late=st("2024", "2025"), l12=st("2025", "2025"),
                yrs={y: st(y, y) for y in ("2021", "2022", "2023", "2024", "2025")},
                n1=sum(t["tier"] == 1 for t in tt), n2=sum(t["tier"] == 2 for t in tt),
                pf2=research.stat([t for t in tt if t["tier"] == 2])["pf_pct"])

def show(name, E):
    M = E["M"]
    print(f"{name:44} n={E['n']:4} ({E['n1']}+{E['n2']}) win={E['win']:5} PF={E['pf_pct']:5} ret={E['ret_pct']:6} | mtm ret={M['ret']:6.1f} DD={M['dd']:4.1f} "
          f"Sh={M['sh']:.2f} inv={M['inv']:4.1f}/{M['maxinv']:.0f} | PF e/l {E['early']}/{E['late']} L12 {E['l12']} t2PF {E['pf2']} | "
          + "/".join(str(v) for v in E["yrs"].values()), flush=True)

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)); cache = {}
    def prep(picked):
        base = build(AS, picked, cache)
        tilted = challenger.stack3cap(base)
        return [dict(t, raw=t["pnl_pct"], R0=t["R"], w=(u["pnl_pct"] / t["pnl_pct"]) if t["pnl_pct"] else 1.0) for t, u in zip(base, tilted)]
    T1 = prep([s for s in raw if tier(s) == 1])
    first = min(t["t"] for t in T1)[:4]
    spy = [b["t"] for b in lab.load_bars()["SPY"]]
    days = [d for d in spy if first <= d[:4] < END]
    print("data", spy[-1][:10], "| window", days[0][:10], days[-1][:10], "| tier1 signals", len(T1))
    champ = evaluate(AS, days, book(T1, [], 0)); show("champion", champ)
    res = {}
    SPECS = [("near-miss (PRIMARY)", None, True), ("miss one, any amount", None, False)] + \
            [(f"near-miss {k} only", k, True) for k in ("z", "vol", "breadth")]
    for nm, only, bounded in SPECS:
        T2 = prep([s for s in raw if tier(s, only, bounded) == 2])
        alone = evaluate(AS, days, book([], T2, 0.5)); show(f"[alone 5%] {nm} (sig {len(T2)})", alone)
        for frac in (0.3, 0.5):
            E = res[(nm, frac)] = evaluate(AS, days, book(T1, T2, frac)); show(f"champ + {nm} @{frac*10:.0f}%", E)
            k = E["M"]["inv"] / champ["M"]["inv"]
            show(f"   control: champion x{k:.2f}", evaluate(AS, days, book(T1, [], 0, k)))
    follow_up(AS, days, raw, prep, T1, champ)

def follow_up(AS, days, raw, prep, T1, champ, draws=500):
    """is the breadth-only gain real? displaced tier-1 trades, a no-displacement overlay, neighbours and a placebo."""
    key = lambda t: (t["sym"], t["t"])
    T2 = prep([s for s in raw if tier(s, "breadth") == 2])
    both = evaluate(AS, days, book(T1, T2, 0.3))
    kept = {key(t) for t in both["trades"] if t["tier"] == 1}; base = {key(t): t for t in champ["trades"]}
    for nm, ts in (("tier-1 trades pushed out", [t for k, t in base.items() if k not in kept]),
                   ("tier-1 trades let in instead", [t for t in both["trades"] if t["tier"] == 1 and key(t) not in base])):
        print(f"{nm}: n={len(ts)} sum of weighted pnl%={sum(t['pnl_pct'] for t in ts):.2f} by year",
              {y: round(sum(t["pnl_pct"] for t in ts if t["t"][:4] == y), 1) for y in sorted({t["t"][:4] for t in ts})})
    alone = lab.portfolio(book([], T2, 0.3), **challenger.DEF_PORT)["trades"]
    over = champ["trades"] + alone; st = research.stat(over); M = mtm(*daily(AS, days, over))
    print(f"overlay without displacement: n={len(over)} PF={st['pf_pct']} mtm ret={M['ret']:.1f} DD={M['dd']:.1f} Sh={M['sh']:.2f} | champion "
          f"PF={champ['pf_pct']} mtm ret={champ['M']['ret']:.1f} DD={champ['M']['dd']:.1f} Sh={champ['M']['sh']:.2f}")
    for y in ("2021", "2022", "2023", "2024", "2025"):
        print("  overlay PF", y, research.stat([t for t in over if t["t"][:4] == y])["pf_pct"], "champion", champ["yrs"][y])
    for floor in (0.0, 0.03, 0.07):
        NEAR["breadth"] = floor
        show(f"champ + breadth {floor:.0%}-10% @3%", evaluate(AS, days, book(T1, prep([s for s in raw if tier(s, "breadth") == 2]), 0.3)))
    NEAR["breadth"] = 0.05
    for frac in (0.1, 1.0):
        show(f"champ + near-miss breadth @{frac*10:.0f}%", evaluate(AS, days, book(T1, T2, frac)))
    pool = prep([s for s in raw if tier(s, bounded=False) == 2 and not tier(s, "breadth") == 2])
    rng = random.Random(5); null = [evaluate(AS, days, book(T1, rng.sample(pool, len(T2)), 0.3)) for _ in range(draws)]
    for nm, f in (("PF", lambda E: E["pf_pct"]), ("ret", lambda E: E["ret_pct"]), ("Sharpe", lambda E: E["M"]["sh"])):
        v = sorted(f(E) for E in null)
        print(f"placebo ({len(T2)} other one-miss signals, {draws} draws, pool {len(pool)}) {nm}: real {f(both):.2f} champion {f(champ):.2f} "
              f"random median {v[draws//2]:.2f}, real beats {100*sum(x < f(both) for x in v)/draws:.0f}%")

if __name__ == "__main__": main()
