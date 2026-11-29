"""Lab run 95 (2026-11-29): qualification MARGIN against the partial-bar problem of run 93. Own idea. Backtest only.
The bot decides ~15 min before the close. Live-computable rule: judge the signal on the observed price AND on a shifted price
obs x (1 + m x sd60). m > 0 = stricter (still qualifies after a small bounce); m < 0 = looser (observed OR shifted).
Same noise model as lab_partialbar (decision = close x (1 + k x sd60 x z), fills at the official close)."""
import datetime, sys
import numpy as np
import lab_partialbar as P0
from lab_partialbar import LO, RULES, indicators, rule_masks, cooldown, sim_noisy_exit, metrics, full_eps
from lab_sector import feats

MARGINS = (-0.2, -0.1, 0.0, 0.05, 0.1, 0.2)

def combine(obs, shifted, m):
    return (obs & shifted) if m > 0 else (obs | shifted) if m < 0 else obs

def noisy_states(AS, PS, dates, k, margins, rng):
    """one noisy history -> per margin a list of candidate trades. All margins share the same noise (paired comparison).
    Breadth stays on the OBSERVED price (a market-wide count; the margin is a per-stock qualification rule)."""
    nd = len(dates); cnt = np.zeros(nd); low = np.zeros(nd); cache = []
    for s, A in AS.items():
        P = PS.get(s); di = A["di"]
        if P is None: continue
        ein = full_eps(P, k, rng); I = indicators(P, ein[P["idx"]])
        r2 = A["r2np"].copy(); r2[P["idx"]] = I["r2"]
        ok = ~np.isnan(r2); ok[:6] = False
        np.add.at(cnt, di[ok], 1); np.add.at(low, di[ok & (r2 < 10)], 1)
        M = rule_masks(I); Z = I["zreg"] < -1.5; shifted = {}
        for m in margins:
            if m:
                J = indicators(P, (1 + ein[P["idx"]]) * (1 + m * P["sd"]) - 1)
                shifted[m] = (rule_masks(J), J["zreg"] < -1.5)
        cache.append((s, A, P, I, M, Z, shifted))
    breadth = np.where(cnt > 30, low / np.maximum(cnt, 1), 0.0)
    return cache, breadth

def candidates(cache, breadth, a200, F, m):
    score = {"A": 90, "E": 65, "F": 60}; out = []; zero = {}
    for s, A, P, I, M, Z, sh in cache:
        n = len(P["c"])
        if s not in zero: zero[s] = np.zeros(n)
        for rn in RULES:
            q = M[rn] & Z                                    # base: rule and zreg on the observed price
            if m: q = combine(q, sh[m][0][rn] & sh[m][1], m)
            base = M[rn] if not m else combine(M[rn], sh[m][0][rn], m)
            # same order as lab_partialbar: cooldown on the rule mask, then vol60 / zreg filters
            for i in cooldown([int(x) for x in P["idx"][base] if x < n - 2]):
                j = i - LO
                if not q[j] or not a200.get(A["t"][i], True): continue
                if breadth[A["di"][i]] < .10 or I["vol60"][j] < 1.75: continue
                r = sim_noisy_exit(A, i, I["atr"][j], zero[s])
                if not r: continue
                f = F.get((s, r["t"])); r.update(sym=s, side="long", rule=rn, score=-f["m3"] if f else score[rn])
                out.append(r)
    out.sort(key=lambda t: RULES.index(t["rule"]))
    return out

def period_pf(taken, y0, y1):
    import research
    return research.stat([t for t in taken if y0 <= t["t"][:4] <= y1])["pf_pct"]

if __name__ == "__main__":
    SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    AS, ctx, PS, dates = P0.setup(); F = feats(AS)
    cut = (datetime.date.fromisoformat(dates[-1]) - datetime.timedelta(days=365)).isoformat()
    print("data through", dates[-1], "seeds", SEEDS)
    for k in (0.0, 0.1, 0.2, 0.3):
        res = {m: [] for m in MARGINS}
        for seed in range(SEEDS if k else 1):
            cache, br = noisy_states(AS, PS, dates, k, MARGINS, np.random.default_rng(1000 + seed))
            for m in MARGINS:
                r = metrics(candidates(cache, br, ctx["a200"], F, m), cut)
                tk = r.pop("taken"); r["early"] = period_pf(tk, "2021", "2023"); r["late"] = period_pf(tk, "2024", "2025")
                res[m].append(r)
        print(f"\n== noise k={k}")
        for m in MARGINS:
            v = res[m]; med = lambda f: np.median([f(r) or 0 for r in v])
            ys = " ".join(f"{y}:{med(lambda r: r['years'].get(y)):.2f}" for y in sorted(v[0]["years"]))
            better = ""
            if m and k:
                better = " | paired share of seeds beating m=0: " + " ".join(
                    f"{key}={100 * np.mean([(a[key] or 0) > (b[key] or 0) for a, b in zip(v, res[0.0])]):.0f}%" for key in ("pf", "ret", "early", "late", "l12"))
            print(f"m={m:+.2f} n={med(lambda r: r['n']):.0f} win={med(lambda r: r['win']):.1f} PF={med(lambda r: r['pf']):.2f} ret={med(lambda r: r['ret']):.1f} "
                  f"mdd={med(lambda r: r['mdd']):.1f} L12={med(lambda r: r['l12']):.2f} PF21-23={med(lambda r: r['early']):.2f} PF24-25={med(lambda r: r['late']):.2f} | {ys}{better}")
