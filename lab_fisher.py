"""Lab run 153 (2026-12-06): Ehlers Fisher Transform and Aroon(25) as conditioners / size tilts of the champion's signals (web idea).
Sources: https://c.mql5.com/forextsd/forum/68/ehlers._fisher_transform.pdf (Ehlers' formula; no usable backtest), https://www.traders.com/Documentation/FEEDbk_docs/2022/02/TradersTips.html (indicator code only). Claims unverified.
Rules fixed before the first run: Fisher(10) on median price, 0.33/0.67 smoothing, value clipped +-0.999 (Ehlers). Aroon-up/down(25).
Splits at the median of the signal set: fisher low/high half; aroon_down==100 (signal-day close region makes a 25d low) vs not; aroon_up>=50 vs <50.
Filters on the live-tilt champion, and 1.25x/0.75x size rules (clip 0.5-1.5). A direction counts only if better on 2021-23 AND 2024-25.
Entries/exits through 2025, 2026 sealed. Backtest only."""
import math, random, statistics
import lab_confluence as LC

END = "2025-12-31"

def fisher(A, i, n=10, warm=60):
    v = f = 0.0
    for k in range(i - warm, i + 1):
        hh = max((A["h"][j] + A["l"][j]) / 2 for j in range(k - n + 1, k + 1)); ll = min((A["h"][j] + A["l"][j]) / 2 for j in range(k - n + 1, k + 1))
        m = (A["h"][k] + A["l"][k]) / 2
        x = 2 * ((m - ll) / (hh - ll) - 0.5) if hh > ll else 0
        v = max(-0.999, min(0.999, 0.33 * x + 0.67 * v))
        f = 0.5 * math.log((1 + v) / (1 - v)) + 0.5 * f
    return f

def aroon(A, i, n=25):
    seg_l = A["l"][i - n:i + 1]; seg_h = A["h"][i - n:i + 1]
    dn = 100 * (n - seg_l[::-1].index(min(seg_l))) / n
    up = 100 * (n - seg_h[::-1].index(max(seg_h))) / n
    return up, dn

def main():
    import sweep, challenger, research, lab
    import portfolio_test as PT
    import lab_filteraudit as FA
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; PORT = challenger.DEF_PORT
    live, flat = challenger.live_like(AS, ctx), challenger.live_like(AS, ctx, tilt=False)
    keep = [j for j, t in enumerate(flat) if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    live, flat = [live[j] for j in keep], [flat[j] for j in keep]
    mults = [(a["pnl_pct"] / b["pnl_pct"] if b["pnl_pct"] else 1.0) for a, b in zip(live, flat)]
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    at = [(AS[t["sym"]], IX[t["sym"]][t["t"]]) for t in flat]
    FI = [fisher(A, i) for A, i in at]; AR = [aroon(A, i) for A, i in at]
    med = statistics.median(FI); print("fisher median", round(med, 2), "n", len(FI))
    def line(name, T):
        P = lab.portfolio(T, **PORT); tt = P["trades"]
        def pf(a, b):
            q = FA.span(tt, a, b); return research.stat(q)["pf_pct"] if q else None
        print(f"{name:34} n={P['n']:4} win={P['win']} PF={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']} L12={pf('2025','2025')} 21-23={pf('2021','2023')} 24-25={pf('2024','2025')} | " + " ".join(f"{y}:{pf(y,y)}" for y in ("2021","2022","2023","2024","2025")))
        return P
    G = {"fisher low half": [f <= med for f in FI], "fisher high half": [f > med for f in FI],
         "aroon_dn==100 (low today)": [a[1] == 100 for a in AR], "aroon_dn<100": [a[1] < 100 for a in AR],
         "aroon_up>=50": [a[0] >= 50 for a in AR], "aroon_up<50": [a[0] < 50 for a in AR]}
    pick = lambda T, on: [t for t, f in zip(T, on) if f]
    line("CHAMPION (live tilt)", live); line("flat all", flat)
    print("-- A. filters (live tilt) + vs 1000 random thinnings (flat)")
    for n, on in G.items():
        print(f"  ({n}: {sum(on)})")
        if sum(on) < 20: continue
        line("only " + n, pick(live, on))
        real = lab.portfolio(pick(flat, on), **PORT)
        res = [lab.portfolio(random.Random(s).sample(flat, sum(on)), **PORT) for s in range(1000)]
        print(f"      thinnings: PF beats {sum((real['pf_pct'] or 0) > (r['pf_pct'] or 0) for r in res)/10:.1f}%, ret beats {sum(real['ret_pct'] > r['ret_pct'] for r in res)/10:.1f}%")
    print("-- B. size rules (placebo: 1000 flag shuffles)")
    for n, on in G.items():
        P = line("more size if " + n, LC.resize(flat, mults, on)); res = []
        for s in range(1000):
            sh = list(on); random.Random(s).shuffle(sh); res.append(lab.portfolio(LC.resize(flat, mults, sh), **PORT))
        print(f"      placebo: PF beats {sum((P['pf_pct'] or 0) > (r['pf_pct'] or 0) for r in res)/10:.1f}%, ret beats {sum(P['ret_pct'] > r['ret_pct'] for r in res)/10:.1f}%")
    print("variants:", len(G) * 2)

if __name__ == "__main__":
    main()
