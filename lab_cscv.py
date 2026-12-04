"""Lab run 139 (2026-12-04): how overfit is the champion's FILTER CHOICE? Own audit after 138 runs, using the
CSCV probability of backtest overfitting (Bailey, Borwein, Lopez de Prado, Zhu) and the deflated Sharpe ratio.
Grid fixed before the first run: every live choice on/off plus neighbours. 2021-2025 only (entries and exits), 2026 sealed.
Backtest only; changes nothing."""
import itertools, math, random, statistics
from statistics import NormalDist
import lab, sweep, challenger
import portfolio_test as PT
import lab_filteraudit as FA
from lab_breadth import breadth_series
from lab_sector import feats

GRID = dict(vol=(None, 1.5, 1.75, 2.0), z=(None, -1.0, -1.5, -2.0), breadth=(None, 0.05, 0.10, 0.15),
            gate=(None, "spy200"), hold=(5, 7, 10), rank=("none", "peer"), tilt=(False, True))
LIVE = dict(vol=1.75, z=-1.5, breadth=0.10, gate="spy200", hold=7, rank="peer", tilt=True)
YEARS = ("2021", "2022", "2023", "2024", "2025")
MONTHS = [f"{y}-{m:02d}" for y in YEARS for m in range(1, 13)]
SIZE = 10.0

def monthly(trades):
    """per exit month: (account %, gross win %, gross loss %, trades). Months without trades are zeros."""
    M = {m: [0.0, 0.0, 0.0, 0] for m in MONTHS}
    for t in trades:
        x = M.get(t["t_exit"][:7])
        if x is None: continue
        p = t["pnl_pct"]; x[0] += SIZE / 100 * p; x[1] += max(p, 0.0); x[2] += max(-p, 0.0); x[3] += 1
    return [tuple(M[m]) for m in MONTHS]

def sharpe(r):
    s = statistics.pstdev(r)
    return statistics.mean(r) / s * math.sqrt(12) if s > 0 else 0.0

def metric(rows, idx, kind):
    if kind == "sharpe": return sharpe([rows[i][0] for i in idx])
    if kind == "ret": return sum(rows[i][0] for i in idx)
    w = sum(rows[i][1] for i in idx); l = sum(rows[i][2] for i in idx)
    return min(w / l, 99.0) if l > 0 else (99.0 if w > 0 else 0.0)

def rel_rank(x, values):
    """share of the other configs that x beats (ties count half): 1 = best, 0 = worst."""
    below = sum(v < x for v in values); equal = sum(v == x for v in values)
    return (below + 0.5 * (equal - 1)) / (len(values) - 1)

def cscv(M, kind, blocks=10, min_trades=30):
    """M: list of monthly row lists. For every split of the blocks into two halves, take the best config in-sample and
    see where it lands out-of-sample. PBO = share of splits where it lands below the median."""
    n = len(M[0]); size = n // blocks
    B = [list(range(k * size, (k + 1) * size)) for k in range(blocks)]
    out = []
    for pick in itertools.combinations(range(blocks), blocks // 2):
        isx = [i for k in pick for i in B[k]]; oos = [i for k in range(blocks) if k not in pick for i in B[k]]
        eligible = [c for c, rows in enumerate(M) if sum(rows[i][3] for i in isx) >= min_trades]
        best = max(eligible, key=lambda c: metric(M[c], isx, kind))
        ov = [metric(M[c], oos, kind) for c in eligible]
        x = metric(M[best], oos, kind)
        out.append(dict(best=best, rank=rel_rank(x, ov), oos=x, ins=metric(M[best], isx, kind), med=statistics.median(ov)))
    return out

def deflated_sharpe(r, trial_sd, trials):
    """probability the true monthly Sharpe is above the best expected from `trials` skill-less tries
    (Bailey & Lopez de Prado). r: monthly returns; trial_sd: stdev of monthly (not annualised) Sharpe across trials."""
    T = len(r); mu = statistics.mean(r); s = statistics.pstdev(r); sr = mu / s
    g3 = sum((x - mu) ** 3 for x in r) / T / s ** 3; g4 = sum((x - mu) ** 4 for x in r) / T / s ** 4
    Z = NormalDist().inv_cdf; e = 0.5772156649
    sr0 = trial_sd * ((1 - e) * Z(1 - 1 / trials) + e * Z(1 - 1 / (trials * math.e)))
    den = math.sqrt(max(1e-12, 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
    return dict(sr=sr, sr0=sr0, skew=g3, kurt=g4, p=NormalDist().cdf((sr - sr0) * math.sqrt(T - 1) / den))

def configs():
    return [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]

def build_all():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)); fl = FA.flags_by_day()
    cache, lists, books, mults = {}, {}, [], {}
    for c in configs():
        k = (c["vol"], c["z"], c["breadth"], c["gate"], c["hold"])
        if k not in lists:
            T = FA.build(AS, raw, cache, vol=c["vol"], z=c["z"], breadth=c["breadth"], gate=c["gate"], hold=c["hold"])
            lists[k] = FA.span(T, "2021", "2025")
        T = lists[k]
        if c["rank"] == "none": T = [dict(t, score=0) for t in T]
        if c["tilt"]:
            for t in T:
                if t["t"] not in mults: mults[t["t"]] = FA.mult(fl(t["t"][:10]))
            T = FA.sized(T, mults)
        taken = FA.port(T)["trades"]
        books.append([t for t in taken if t["t_exit"] < "2026"])
    return books

def main():
    C = configs(); books = build_all(); M = [monthly(b) for b in books]
    live = C.index(LIVE); n = len(C); all_idx = list(range(60))
    print("configs", n, "distinct monthly paths", len({tuple(m) for m in M}), "| live trades", len(books[live]),
          "PF", round(metric(M[live], all_idx, "pf"), 2), "sharpe", round(metric(M[live], all_idx, "sharpe"), 2), "ret", round(metric(M[live], all_idx, "ret"), 1))
    eligible = [i for i in range(n) if len(books[i]) >= 60]
    for kind in ("sharpe", "pf", "ret"):
        v = [metric(M[i], all_idx, kind) for i in eligible]
        print(f"\n== {kind}: full 2021-25, live {metric(M[live], all_idx, kind):.2f}, median config {statistics.median(v):.2f}, max {max(v):.2f}, live beats {rel_rank(metric(M[live], all_idx, kind), v):.1%} of {len(v)}")
        R = cscv(M, kind)
        q = lambda k: statistics.median(x[k] for x in R)
        print(f"CSCV {len(R)} splits: PBO {sum(x['rank'] < .5 for x in R) / len(R):.1%} | IS-best median IS {q('ins'):.2f} -> OOS {q('oos'):.2f} (median config OOS {q('med'):.2f}) | median OOS percentile {q('rank'):.1%}")
        lv = []
        for pick in itertools.combinations(range(10), 5):
            oos = [i for k in range(10) if k not in pick for i in range(k * 6, k * 6 + 6)]
            lv.append((metric(M[live], oos, kind), rel_rank(metric(M[live], oos, kind), [metric(M[i], oos, kind) for i in eligible])))
        print(f"   live config OOS median {statistics.median(a for a, _ in lv):.2f}, median percentile {statistics.median(b for _, b in lv):.1%}, worst {min(b for _, b in lv):.1%}")
        print("   most common IS winners:")
        for c, k in sorted({b: sum(x['best'] == b for x in R) for b in {x['best'] for x in R}}.items(), key=lambda x: -x[1])[:4]:
            print(f"     {k:3}x {C[c]} n={len(books[c])}")
        print("   expanding walk-forward (pick on earlier years, apply next):")
        chain, base = [], []
        for y in range(1, 5):
            tr = list(range(12 * y)); te = list(range(12 * y, 12 * y + 12))
            el = [c for c in range(n) if sum(M[c][i][3] for i in tr) >= 30]
            best = max(el, key=lambda c: metric(M[c], tr, kind)); chain += [M[best][i] for i in te]; base += [M[live][i] for i in te]
            print(f"     {YEARS[y]}: chosen {metric(M[best], te, kind):6.2f} live {metric(M[live], te, kind):6.2f} median {statistics.median(metric(M[c], te, kind) for c in el):6.2f} | {C[best]}")
        print(f"     2022-25 chosen {metric(chain, range(48), kind):.2f} vs live {metric(base, range(48), kind):.2f}")
    print("\n== marginal effect of each choice (average over all other settings), per year: account % / pooled PF")
    for dim, vals in GRID.items():
        for v in vals:
            ids = [i for i, c in enumerate(C) if c[dim] == v]
            cells = []
            for y in range(6):
                idx = all_idx if y == 5 else list(range(12 * y, 12 * y + 12))
                w = sum(M[i][m][1] for i in ids for m in idx); l = sum(M[i][m][2] for i in ids for m in idx)
                cells.append(f"{sum(metric(M[i], idx, 'ret') for i in ids) / len(ids):6.1f}/{w / l:4.2f}")
            print(f"{dim:8} {str(v):7}{'*' if LIVE[dim] == v else ' '} " + " ".join(cells) + f"  med sharpe {statistics.median(metric(M[i], all_idx, 'sharpe') for i in ids):.2f}")
    print("\n== deflated Sharpe of the live config (60 months)")
    r = [x[0] for x in M[live]]
    srs = [statistics.mean([x[0] for x in M[i]]) / statistics.pstdev([x[0] for x in M[i]]) for i in eligible]
    sd = statistics.pstdev(srs)
    print("stdev of monthly Sharpe across grid", round(sd, 3), "| null sd 1/sqrt(T)", round(1 / math.sqrt(60), 3))
    for trials in (100, 1000, 10000):
        for nm, s in (("grid sd", sd), ("null sd", 1 / math.sqrt(60))):
            d = deflated_sharpe(r, s, trials)
            print(f"trials {trials:6} {nm}: live SR {d['sr']:.3f} hurdle {d['sr0']:.3f} prob {d['p']:.3f} (skew {d['skew']:.2f} kurt {d['kurt']:.1f})")
    # sanity control: the same CSCV on skill-less variants (random sign-flipped months of the live path)
    rng = random.Random(1); null = []
    for _ in range(20):
        fake = []
        for _c in range(200):
            fake.append([(x[0] * s, x[1] if s > 0 else x[2], x[2] if s > 0 else x[1], x[3]) for x, s in ((x, rng.choice((1, -1))) for x in M[live])])
        R = cscv(fake, "sharpe"); null.append(sum(x["rank"] < .5 for x in R) / len(R))
    print("\ncontrol: PBO of 200 skill-less sign-flipped configs, median over 20 draws", statistics.median(null))

if __name__ == "__main__":
    main()
