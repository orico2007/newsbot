"""Lab run 112 (2026-12-01): ONE-TIME 2026 confirmation of the WATCH ITEM left by run 108: size up live mean-reversion signals
whose price-linked peers were WEAK over 21 sessions. Own idea / follow-up (no web source). Backtest only.

FROZEN RULE (run 108; nothing is re-tuned here): peers = 10 stocks with the highest positive correlation of SPY-residual daily
returns over the prior 252 sessions; peer value = correlation-weighted 21d return; rank it in that day's cross-section.
rank < 0.5 -> 1.25x, otherwise 0.75x, no links -> 1.0x. Primary version, as the watch item words it ("clipped like the other
tilts"): the multiplier of ALL tilt flags together is clipped to 0.5-1.5x. Run 108's screen did NOT clip (range 0.375-1.875x);
that version is reported as secondary.
BAR, written before 2026 was opened: promotion candidate only if the PRIMARY version beats the champion on total return, profit
factor, last-12-months PF, PF in all but at most one of 2021/2023/2024/2025/2026, and PF in 2026 alone; and beats random flags
of the same count on PF and return in at least 90% of draws over the full span.
Usage: python3 lab_weakpeer.py [open2026]   (without the argument nothing dated 2026 is printed)"""
import datetime, random, sys
import challenger, research
import lab_filteraudit as FA
from lab_peerlead import Links, spy_series, feat
from lab_cgo import setup, live_signals
from lab_capsim import sim as capped_sim

HI, LO, CLIP = 1.25, 0.75, (0.5, 1.5)

def peer_mult(weak, linked):
    return (HI if weak else LO) if linked else 1.0

def combine(live_mult, weak, linked, clip=True):
    """total size multiplier: live (already clipped) tilt times the peer flag; clip=True clips the total again."""
    m = live_mult * peer_mult(weak, linked)
    return min(CLIP[1], max(CLIP[0], m)) if clip else m

def live_mults(flat, tilted):
    flag = FA.flags_by_day()
    out = []
    for f, t in zip(flat, tilted):
        out.append(t["pnl_pct"] / f["pnl_pct"] if f["pnl_pct"] else FA.mult(flag(f["t"][:10])))
    return out

def apply(flat, base_m, linked, weak, clip=True):
    out = []
    for t, m in zip(flat, base_m):
        k = (t["sym"], t["t"]); x = combine(m, k in weak, k in linked, clip) if weak is not None else m
        out.append(dict(t, pnl_pct=t["pnl_pct"] * x, m=x))
    return out

def l12(P, cut): return research.stat([t for t in P["trades"] if t["t"] >= cut])["pf_pct"]

def years(P):
    return {y: research.stat([t for t in P["trades"] if t["t"][:4] == y])["pf_pct"] for y in sorted({t["t"][:4] for t in P["trades"]})}

def line(name, T, cut):
    P = FA.port(T); mm = sum(t["m"] for t in P["trades"]) / len(P["trades"])
    print(f"{name:36} n={P['n']:3} win={P['win']:5} PF={P['pf_pct']:5} ret={P['ret_pct']:6} DD={P['mdd']:4} L12={l12(P, cut):5} "
          f"avgMult={mm:.3f} | " + " ".join(f"{y}:{v}" for y, v in years(P).items()), flush=True)
    return P

def passes_bar(champ, new, cut, rand_pf_share, rand_ret_share):
    a, b = years(champ), years(new)
    yrs = [y for y in ("2021", "2023", "2024", "2025", "2026") if y in a and y in b]
    c = {"return": new["ret_pct"] > champ["ret_pct"], "PF": new["pf_pct"] > champ["pf_pct"], "L12 PF": l12(new, cut) > l12(champ, cut),
         "years": sum(b[y] > a[y] for y in yrs) >= len(yrs) - 1, "2026": b.get("2026", 0) > a.get("2026", 0),
         "random flags": rand_pf_share >= 90 and rand_ret_share >= 90}
    return c

def random_flags(flat, base_m, linked, n_weak, clip, real, draws=1000, span=None):
    pool = sorted(linked); res = []
    for k in range(draws):
        T = apply(flat, base_m, linked, set(random.Random(k).sample(pool, n_weak)), clip)
        x = FA.port(FA.span(T, *span) if span else T); res.append((x["pf_pct"], x["ret_pct"]))
    return (100 * sum(real["pf_pct"] > a for a, _ in res) / draws, 100 * sum(real["ret_pct"] > b for _, b in res) / draws)

def main(open2026=False):
    AS, ctx, last, IX, stocks, cal, ends = setup(); L = Links(AS, IX, stocks, cal, spy_series())
    flat = live_signals(AS, ctx); tilted = challenger.stack3cap(flat)
    if not open2026:
        keep = [j for j, t in enumerate(flat) if t["t"][:4] <= "2025"]
        flat, tilted = [flat[j] for j in keep], [tilted[j] for j in keep]
        cut = "2025-01-01"; end = "2025"
    else:
        cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat(); end = "2026"
    base_m = live_mults(flat, tilted)
    F = {(t["sym"], t["t"]): feat(L, t, 21) for t in flat if t["sym"] in stocks}
    linked = {k for k, v in F.items() if v}; weak = {k for k in linked if F[k][0] < .5}
    print("data through", last, "| span 2021 -", end, "| signals", len(flat), "linked", len(linked), "weak peers", len(weak))
    champ = line("champion", apply(flat, base_m, linked, None), cut)
    prim = line("+ weak-peer tilt, clipped (PRIMARY)", apply(flat, base_m, linked, weak, True), cut)
    sec = line("+ weak-peer tilt, unclipped (run 108)", apply(flat, base_m, linked, weak, False), cut)

    print("\nrandom flags, same count among linked signals (share of 1000 draws the real flag beats)")
    spans = [("2021", "2025")] + ([("2026", "2026"), ("2021", "2026")] if open2026 else [])
    shares = {}
    for nm, clip in (("clipped", True), ("unclipped", False)):
        for a, b in spans:
            pool = {k for k in linked if a <= k[1][:4] <= b}
            idx = [j for j, t in enumerate(flat) if a <= t["t"][:4] <= b]
            fs, ms = [flat[j] for j in idx], [base_m[j] for j in idx]
            real = FA.port(apply(fs, ms, pool, weak & pool, clip))
            s = random_flags(fs, ms, pool, len(weak & pool), clip, real)
            shares[nm, a, b] = s
            print(f"  {nm:9} {a}-{b}: PF beats {s[0]:.0f}% | return beats {s[1]:.0f}%")

    print("\nsignal level, equal size (every linked signal, not only portfolio picks)")
    for a, b in spans:
        for nm, S in (("weak peers", weak), ("other peers", linked - weak)):
            x = [t for t in flat if (t["sym"], t["t"]) in S and a <= t["t"][:4] <= b]
            if x:
                s = research.stat(x)
                print(f"  {a}-{b} {nm:11} n={len(x):3} win={100 * sum(t['pnl_pct'] > 0 for t in x) / len(x):5.1f} PF={s['pf_pct']} avg={sum(t['pnl_pct'] for t in x) / len(x):.2f}% "
                      f"entry days={len({t['t'] for t in x})}")

    print("\nsame average size as the champion, and a gross-exposure cap (realized-exit equity; PF/return from the capped book)")
    T = apply(flat, base_m, linked, weak, True)
    mean = lambda P: sum(t["m"] for t in P["trades"]) / len(P["trades"])
    scale = mean(champ) / mean(prim)
    line("PRIMARY rescaled to champion avg size", [dict(t, pnl_pct=t["pnl_pct"] * scale, m=t["m"] * scale) for t in T], cut)
    for nm, P in (("champion", champ), ("primary", prim), ("unclipped", sec)):
        taken = [dict(t, pnl_pct=t["pnl_pct"] / t["m"]) for t in P["trades"]]
        for cap in (None, 90):
            r, dd, done = capped_sim(taken, lambda t: t["m"], cap)
            w = sum(sz * t["pnl_pct"] for t, sz in done if t["pnl_pct"] > 0); lo = -sum(sz * t["pnl_pct"] for t, sz in done if t["pnl_pct"] < 0)
            gross = max(sum(10 * u["m"] for u in taken if u["t"] <= t["t"] < u["t_exit"]) for t in taken)
            print(f"  {nm:9} cap={cap or 'none':>4}: PF={w / lo:.2f} ret={r:.1f} DD={dd:.1f} trades={len(done)} | peak wanted gross {gross:.0f}%")

    if open2026:
        s = shares["clipped", "2021", "2026"]; c = passes_bar(champ, prim, cut, *s)
        print("\nbar:", c, "->", "PROMOTION CANDIDATE" if all(c.values()) else "FAILS")

if __name__ == "__main__":
    main("open2026" in sys.argv)
