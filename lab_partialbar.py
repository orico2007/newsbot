"""Lab run 93 (2026-11-29): partial-bar robustness of the LIVE mean-reversion setup. Own idea. Backtest only.
Every backtest decides on the official close. The bot decides about 15 minutes before the close on an unfinished daily bar
(entries in bot._mr_scan, exits in bot.swing_pass). No intraday history is available, so this perturbs the DECISION price:
decision = close x (1 + k x sd60 x z), z ~ N(0,1), k = size of the remaining move as a share of one day's stdev.
Fills stay at the official close (neutral). Filling at the perturbed price while the close is held fixed would build in a fake
reversal (buying below a close that is already known), so it is not used.
Part 2: the live SPY volume flag compares today's PARTIAL volume with full prior days; scale the true ratio by f."""
import datetime, statistics
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
import lab, sweep, challenger, research
from sweep import SLIP
from lab_sector import feats

LO = 205
RULES = ("A", "E", "F")

def prep(A):
    """arrays for one stock, index i >= LO, plus the Wilder RSI(2) state after each bar."""
    c = np.array(A["c"], float); n = len(c)
    ag = np.zeros(n); al = np.zeros(n)
    d = np.diff(c)
    g, l = np.maximum(d[:2], 0).sum() / 2, np.maximum(-d[:2], 0).sum() / 2
    ag[2], al[2] = g, l
    for i in range(3, n):
        g = (g + max(d[i - 1], 0)) / 2; l = (l + max(-d[i - 1], 0)) / 2
        ag[i], al[i] = g, l
    idx = np.arange(LO, n)
    rets = c[1:] / c[:-1] - 1                                   # rets[j-1] = return of bar j
    R = swv(rets, 60)[idx - 60]                                  # last 60 returns ending at bar i
    num = lambda k: np.array([x if x is not None else np.nan for x in A[k]], float)
    return dict(idx=idx, c=c, h=np.array(A["h"], float), l=np.array(A["l"], float), ag=ag, al=al, R=R,
                W=swv(c, 20)[idx - 19], atr=num("atr"), s20=num("s20"), s50=num("s50"), s200=num("s200"), sd=R.std(axis=1, ddof=1))

def indicators(P, eps):
    """indicators on a bar whose last price is close x (1 + eps); eps is an array aligned with P['idx']."""
    i = P["idx"]; c = P["c"]; px = c[i] * (1 + eps); shift = px - c[i]
    h = np.maximum(P["h"][i], px); l = np.minimum(P["l"][i], px); pc = c[i - 1]
    d = px - pc
    ag = (P["ag"][i - 1] + np.maximum(d, 0)) / 2; al = (P["al"][i - 1] + np.maximum(-d, 0)) / 2
    with np.errstate(divide="ignore", invalid="ignore"):
        r2 = np.where(al > 0, 100 - 100 / (1 + ag / al), 100.0)
        ibs = np.where(h > l, (px - l) / (h - l), 0.5)
    tr = np.maximum.reduce([h - l, np.abs(h - pc), np.abs(l - pc)])
    atr = (P["atr"][i - 1] * 13 + tr) / 14
    R = P["R"].copy(); R[:, -1] = px / pc - 1
    W = P["W"].copy(); W[:, -1] = px
    x = np.arange(20) - 9.5
    slope = (W - W.mean(axis=1, keepdims=True)) @ x / (x @ x)
    res = W - W.mean(axis=1, keepdims=True) - slope[:, None] * x
    rs = res.std(axis=1)
    zreg = np.where(rs > 0, (res[:, -1] - res.mean(axis=1)) / np.where(rs > 0, rs, 1), 0.0)
    return dict(px=px, r2=r2, ibs=ibs, atr=atr, s20=P["s20"][i] + shift / 20, s50=P["s50"][i] + shift / 50,
                s200=P["s200"][i] + shift / 200, ret3=(px / c[i - 3] - 1) * 100, vol60=R.std(axis=1, ddof=1) * 100, zreg=zreg)

def rule_masks(I):
    trend = (I["px"] > I["s50"]) & (I["s50"] > I["s200"])
    return {"A": trend & (I["r2"] < 5) & (I["ibs"] < .25) & (I["atr"] / I["px"] * 100 < 4),
            "E": trend & (I["r2"] < 10) & (I["px"] < I["s20"] - 1.5 * I["atr"]) & (I["px"] >= 15),
            "F": trend & (I["r2"] < 5) & (I["ret3"] > -12)}

def cooldown(positions, gap=3):
    out, nxt = [], 0
    for i in positions:
        if i >= nxt: out.append(i); nxt = i + gap
    return out

def sim_noisy_exit(A, i, atr, exit_eps, stop_k=4.0, hold=7):
    """sweep.sim long + 'close above prior high' exit, but the exit DECISION uses close x (1 + exit_eps[j]); fill at the close."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; n = len(c)
    entry = c[i] * (1 + SLIP / 100); stop = entry - stop_k * atr; last = min(n - 1, i + hold)
    if last <= i: return None
    px, jx = None, last
    for j in range(i + 1, last + 1):
        if o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if c[j] * (1 + exit_eps[j]) > h[j - 1]: px, jx = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) / entry - 1) * 100
    return {"t": A["t"][i], "te": A["t"][jx], "t_exit": A["t"][jx], "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100), "held": jx - i}

def full_eps(P, k, rng):
    """per-bar relative noise for a whole series (zero where there is no 60-return history)."""
    e = np.zeros(len(P["c"])); e[P["idx"]] = k * P["sd"] * rng.standard_normal(len(P["idx"]))
    return e

def run_once(AS, PS, a200, F, dates_of, k_in, k_out, rng, fill_at_decision=False):
    """one noisy history -> candidate trades of the live setup (breadth >= 10%, vol60 >= 1.75, zreg < -1.5)."""
    nd = len(dates_of); cnt = np.zeros(nd); low = np.zeros(nd); hits = []
    for s, A in AS.items():
        P = PS.get(s); di = A["di"]
        if P is None: continue
        ein = full_eps(P, k_in, rng); eout = full_eps(P, k_out, rng) if k_out else np.zeros(len(P["c"]))
        I = indicators(P, ein[P["idx"]])
        # breadth: bars before LO keep their true RSI2
        r2 = A["r2np"].copy(); r2[P["idx"]] = I["r2"]
        ok = ~np.isnan(r2); ok[:6] = False
        np.add.at(cnt, di[ok], 1); np.add.at(low, di[ok & (r2 < 10)], 1)
        M = rule_masks(I); n = len(P["c"])
        for rn in RULES:
            for i in cooldown([int(x) for x in P["idx"][M[rn]] if x < n - 2]):
                j = i - LO
                if a200.get(A["t"][i], True): hits.append((s, i, rn, I["vol60"][j], I["zreg"][j], I["atr"][j], eout, ein[i]))
    breadth = np.where(cnt > 30, low / np.maximum(cnt, 1), 0.0)
    score = {"A": 90, "E": 65, "F": 60}; out = []
    for s, i, rn, v, z, atr, eout, ein in hits:
        A = AS[s]
        if breadth[A["di"][i]] < .10 or v < 1.75 or z >= -1.5: continue
        r = sim_noisy_exit(A, i, atr, eout)
        if not r: continue
        if fill_at_decision:                                      # upper bound, biased UP by construction (see the header)
            r["pnl_pct"] = ((1 + r["pnl_pct"] / 100) / (1 + ein) - 1) * 100
        f = F.get((s, r["t"])); r.update(sym=s, side="long", rule=rn, score=-f["m3"] if f else score[rn])
        out.append(r)
    out.sort(key=lambda t: RULES.index(t["rule"]))                # same tie order as portfolio_test.gen
    return out

def metrics(T, cut):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    l12 = research.stat([t for t in tt if t["t"] >= cut])
    ys = {y: research.stat([t for t in tt if t["t"][:4] == y])["pf_pct"] for y in sorted({t["t"][:4] for t in tt})}
    return dict(n=P["n"], win=P["win"], pf=P["pf_pct"], ret=P["ret_pct"], mdd=P["mdd"], l12=l12["pf_pct"], years=ys, taken=tt)

def setup():
    AS, ctx = sweep.load_all()
    dates = sorted({d for A in AS.values() for d in A["t"]}); pos = {d: i for i, d in enumerate(dates)}
    for A in AS.values():
        A["di"] = np.array([pos[d] for d in A["t"]]); A["r2np"] = np.array([x if x is not None else np.nan for x in A["r2"]], float)
    PS = {s: prep(A) for s, A in AS.items() if len(A["c"]) > LO + 2}
    return AS, ctx, PS, dates

def tilt(T, rk, ib, vr, vol_f=1.0):
    out = []
    for t in T:
        d = t["t"]; m = 1.0
        for on in ((rk.get(d) or 0) >= .5, ib.get(d, 1) < .3, vr.get(d, 0) * vol_f >= 1.1): m *= 1.25 if on else .75
        out.append(dict(t, pnl_pct=t["pnl_pct"] * min(1.5, max(.5, m))))
    return out

if __name__ == "__main__":
    AS, ctx, PS, dates = setup(); F = feats(AS)
    last = dates[-1]; cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    ref = run_once(AS, PS, ctx["a200"], F, dates, 0, 0, np.random.default_rng(0)); R = metrics(ref, cut)
    print("data through", last)
    print("ref (k=0):", {k: R[k] for k in R if k != "taken"})
    key = lambda t: (t["sym"], t["t"]); refkeys = {key(t) for t in R["taken"]}
    SEEDS = 200
    print(f"\n== part 1: noisy decision price, {SEEDS} seeds per row; median [p5, p95]")
    for name, ki, ko in (("entry k=0.1", .1, 0), ("entry k=0.2", .2, 0), ("entry k=0.3", .3, 0), ("entry k=0.5", .5, 0),
                         ("exit only k=0.2", 0, .2), ("entry+exit k=0.2", .2, .2), ("entry+exit k=0.3", .3, .3), ("entry+exit k=0.5", .5, .5)):
        res = []; kept = []; grp = {"kept": [], "added": []}
        for seed in range(SEEDS):
            m = metrics(run_once(AS, PS, ctx["a200"], F, dates, ki, ko, np.random.default_rng(1000 + seed)), cut)
            keys = {key(t) for t in m["taken"]}; kept.append(len(keys & refkeys) / len(refkeys))
            if seed < 50:
                for t in m["taken"]: grp["kept" if key(t) in refkeys else "added"].append(t)
            del m["taken"]; res.append(m)
        def q(f):
            v = np.array([f(m) for m in res], float)
            return f"{np.median(v):.2f} [{np.percentile(v, 5):.2f}, {np.percentile(v, 95):.2f}]"
        print(f"{name:18} n {q(lambda m: m['n'])} | win {q(lambda m: m['win'])} | PF {q(lambda m: m['pf'])} | ret {q(lambda m: m['ret'])} | mdd {q(lambda m: m['mdd'])} | L12 {q(lambda m: m['l12'])}")
        print(f"{'':18} PF by year (median): " + " ".join(f"{y}:{np.median([m['years'].get(y) or 0 for m in res]):.2f}" for y in R["years"]))
        print(f"{'':18} ref trades still taken: {100 * np.median(kept):.0f}% | " + " | ".join(
            f"{g} trades (50 seeds): PF {research.stat(v)['pf_pct']} win {research.stat(v)['win']} avg% {research.stat(v)['avg_pct']}" for g, v in grp.items() if v))
    print("\n-- other bound: same noisy signals but filled at the decision price (biased UP: the close is held fixed, so buying under it is a built-in gain)")
    for k in (.1, .2, .3):
        res = [metrics(run_once(AS, PS, ctx["a200"], F, dates, k, 0, np.random.default_rng(1000 + sd), True), cut) for sd in range(50)]
        print(f"  entry k={k}: median PF {np.median([m['pf'] for m in res]):.2f} ret {np.median([m['ret'] for m in res]):.1f} L12 {np.median([m['l12'] for m in res]):.2f}")
    print("\n== part 2: SPY volume flag seen as f x the true full-day ratio (clipped 3-flag tilt, PF size-weighted)")
    rk, ib, vr = challenger.disp_rank(), challenger.spy_ibs(), challenger.spy_volratio()
    days = sorted({t["t"] for t in R["taken"]})
    def line(name, T):
        m = metrics(T, cut)
        print(f"{name:34} n={m['n']} PF={m['pf']} ret={m['ret']} mdd={m['mdd']} L12={m['l12']} years={m['years']}")
    line("flat 10%", ref)
    for f in (1.0, .9, .8, .7, .5, 0.0):
        on = sum(vr.get(d, 0) * f >= 1.1 for d in days)
        line(f"f={f} (flag on {on}/{len(days)} entry days)", tilt(ref, rk, ib, vr, f))
    mults = lambda f: [b["pnl_pct"] / a["pnl_pct"] for a, b in zip(ref, tilt(ref, rk, ib, vr, f)) if a["pnl_pct"]]
    for f in (1.0, .8, .5, 0.0): print(f"  mean size multiplier at f={f}: {statistics.mean(mults(f)):.2f}")
    allr = [v for d, v in vr.items() if d >= "2021"]
    print("share of ALL sessions with flag on:", {f: round(sum(v * f >= 1.1 for v in allr) / len(allr), 2) for f in (1.0, .9, .8, .7, .5)})
