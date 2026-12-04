"""Lab run 140, robustness of the conditioner (added AFTER seeing it; diagnostics only, nothing re-selected). 2026 sealed.
Result: the same-day state looks good on the trades the champion takes; the state of the previous close does not."""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
import lab_rebal as R

def pf(v): return lab.research.stat(v)["pf_pct"] if v else None

def weighted_pf(T, w):
    return lab.research.stat([dict(t, pnl_pct=t["pnl_pct"] * w(t["t"][:10])) for t in T])["pf_pct"]

def main():
    days, rs, rb = R.load()
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < R.END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if "2021" <= t["t"][:4] < R.END]
    def line(name, st):
        on = [t for t in flat if st.get(t["t"][:10])]; off = [t for t in flat if st.get(t["t"][:10]) is False]
        P = lab.portfolio([dict(t, pnl_pct=t["pnl_pct"] * (1.25 if st.get(t["t"][:10]) else 0.75)) for t in live], **challenger.DEF_PORT)
        tt = P["trades"]
        # same average size as the champion: rescale so both books deploy equal capital
        k = len(tt) / sum(1.25 if st.get(t["t"][:10]) else 0.75 for t in tt)
        print(f"{name:44} on n={len(on):3} pf={pf(on)} off n={len(off):3} pf={pf(off)} | tilt pf={P['pf_pct']} ret={P['ret_pct']} (size-matched x{k:.2f}) dd={P['mdd']} | "
              + " ".join(str(pf([t for t in tt if t['t'][:4] == y])) for y in ("2021", "2023", "2024", "2025")))
    def under(sig): return {d: x < 0 for d, x in zip(days, sig)}
    base = under(R.threshold_signal(rs, rb))
    line("primary: bands 0..2.5%", base)
    for nm, bands in (("band 0 only (yesterday's drift)", [0.0]), ("bands 0..1%", R.BANDS[:11]), ("bands 1..2.5%", R.BANDS[10:]),
                      ("band 2.5% only", [0.025]), ("bands 0..5%", [k / 1000 for k in range(51)]), ("never rebalance", [9.0])):
        line(nm, under(R.threshold_signal(rs, rb, bands)))
    cross = lab.load_bars("bars_cache/cross.json.gz")
    spy = {x["t"][:10]: x["c"] for x in lab.load_bars()["SPY"]}
    for s in ("TLT", "LQD", "SHY"):
        b = {x["t"][:10]: x["c"] for x in cross[s]}
        line(f"{s} as the bond leg", under(R.threshold_signal(rs, R.returns([b[d] for d in days]))))
    line("cash as the bond leg (stocks only)", under(R.threshold_signal(rs, [0.0] * len(days))))
    print("-- simpler states (is it just a SPY dip?)")
    c = [spy[d] for d in days]
    ief = {x["t"][:10]: x["c"] for x in cross["IEF"]}; q = [spy[d] / ief[d] for d in days]
    for n in (1, 5, 10, 20, 60):
        line(f"SPY {n}d return < 0", {days[i]: c[i] < c[i - n] for i in range(n, len(days))})
        line(f"SPY/IEF {n}d change < 0", {days[i]: q[i] < q[i - n] for i in range(n, len(days))})
    # inside SPY-dip and SPY-up days, does the signal still separate?
    for n in (5, 20):
        for lab_, want in (("down", True), ("up", False)):
            dip = {days[i]: c[i] < c[i - n] for i in range(n, len(days))}
            sub = [t for t in flat if dip.get(t["t"][:10]) is want]
            on = [t for t in sub if base.get(t["t"][:10])]; off = [t for t in sub if base.get(t["t"][:10]) is False]
            print(f"  within SPY {n}d {lab_:4}: underweight n={len(on)} pf={pf(on)} | overweight n={len(off)} pf={pf(off)}")
    # placebo: circular shifts of the state series over 2021-25 signal days
    idx = [d for d in days if "2021" <= d[:4] < R.END and d in base]; s = [base[d] for d in idx]; n = len(s)
    def tilt_pf(q):
        st = dict(zip(idx, q)); return weighted_pf(flat, lambda d: 1.25 if st.get(d) else 0.75)
    def gap(q):
        st = dict(zip(idx, q))
        a = [t["pnl_pct"] for t in flat if st.get(t["t"][:10])]; b = [t["pnl_pct"] for t in flat if st.get(t["t"][:10]) is False]
        return statistics.fmean(a) - statistics.fmean(b) if a and b else 0.0
    shifts = [s[-k:] + s[:-k] for k in range(21, n - 21)]
    for nm, f in (("tilted PF (all signals)", tilt_pf), ("avg-return gap on-off", gap)):
        real = f(s); other = [f(q) for q in shifts]
        print(f"placebo {nm}: real {real:.2f}, beats {100 * sum(o < real for o in other) / len(other):.1f}% of {len(other)} shifts")
    on = [t["pnl_pct"] for t in flat if base.get(t["t"][:10])]; off = [t["pnl_pct"] for t in flat if base.get(t["t"][:10]) is False]
    print(f"avg % per trade: underweight {statistics.fmean(on):.2f} ({len(on)}), overweight {statistics.fmean(off):.2f} ({len(off)})")
    # bootstrap the gap by signal month (trades cluster)
    M = {}
    for t in flat:
        if t["t"][:10] in base: M.setdefault(t["t"][:7], []).append((base[t["t"][:10]], t["pnl_pct"]))
    keys = list(M); rnd = random.Random(0); gaps = []
    for _ in range(4000):
        S = [x for k in rnd.choices(keys, k=len(keys)) for x in M[k]]
        a = [p for u, p in S if u]; b = [p for u, p in S if not u]
        if a and b: gaps.append(statistics.fmean(a) - statistics.fmean(b))
    gaps.sort()
    print(f"month-bootstrap of the gap: 5%..95% = {gaps[len(gaps) // 20]:.2f} .. {gaps[-len(gaps) // 20]:.2f}; share <= 0 = {sum(g <= 0 for g in gaps) / len(gaps):.3f}; signal months {len(keys)}")
    print("  underweight days share", round(sum(s) / n, 2))

def portfolio_placebo():
    """same circular-shift test on the trades the champion portfolio actually takes (the tilt does not change which)."""
    days, rs, rb = R.load()
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < R.END]
    taken = lab.portfolio(live, **challenger.DEF_PORT)["trades"]
    th = R.threshold_signal(rs, rb)
    idx = [d for d in days if "2021" <= d[:4] < R.END]; s = [x < 0 for d, x in zip(days, th) if "2021" <= d[:4] < R.END]
    def f(q):
        st = dict(zip(idx, q)); T = [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if st.get(t["t"][:10]) else 0.75)) for t in taken]
        w = sum(1.25 if st.get(t["t"][:10]) else 0.75 for t in taken) / len(T)
        return lab.research.stat(T)["pf_pct"], sum(t["pnl_pct"] for t in T) / len(T) / w
    real = f(s); other = [f(s[-k:] + s[:-k]) for k in range(21, len(s) - 21)]
    for i, nm in enumerate(("tilted PF", "size-weighted avg % per trade")):
        print(f"champion portfolio placebo, {nm}: real {real[i]:.2f}, beats {100 * sum(o[i] < real[i] for o in other) / len(other):.1f}% of {len(other)} shifts (median {statistics.median(o[i] for o in other):.2f})")

def slot_robustness(draws=300):
    """does the tilt's improvement survive other slot priorities and portfolio limits? (the all-signal gap is much smaller
    than the champion-portfolio gap, so check how much of it depends on which signals got the slots)"""
    days, rs, rb = R.load()
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < R.END]
    st = {d: x < 0 for d, x in zip(days, R.threshold_signal(rs, rb))}
    def one(T, port):
        tk = lab.portfolio(T, **port)["trades"]
        til = [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if st.get(t["t"][:10]) else 0.75)) for t in tk]
        return len(tk), lab.research.stat(tk)["pf_pct"], lab.research.stat(til)["pf_pct"]
    print("limits (size_pct / max_pos / per_day / sector_cap): n, PF champion -> with tilt")
    for kw in ({}, dict(per_day=2), dict(per_day=8), dict(max_pos=8), dict(max_pos=20), dict(sector_cap=4),
               dict(max_pos=999, per_day=999, sector_cap=0)):
        port = dict(challenger.DEF_PORT, **kw); n, a, b = one(live, port)
        print(f"  {str(kw or 'champion limits'):52} n={n:3} {a} -> {b} ({b / a - 1:+.0%})")
    rnd = random.Random(1); gain = []
    for _ in range(draws):
        n, a, b = one([dict(t, score=rnd.random()) for t in live], challenger.DEF_PORT); gain.append(b / a - 1)
    gain.sort()
    print(f"random slot priority, {draws} draws: PF gain median {gain[draws // 2]:+.1%}, 5%..95% {gain[draws // 20]:+.1%} .. {gain[-draws // 20]:+.1%}")

def dedup_placebo():
    """circular-shift test with no portfolio limits (one position per symbol), and on first signals vs repeat signals."""
    days, rs, rb = R.load()
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < R.END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if "2021" <= t["t"][:4] < R.END]
    first = lab.portfolio(live, max_pos=999, per_day=999, size_pct=10, sector_cap=0)["trades"]
    keys = {(t["sym"], t["t"]) for t in first}
    sets = {"no limits (one per symbol)": first, "repeat signals (symbol already held)": [t for t in flat if (t["sym"], t["t"]) not in keys]}
    st = {d: x < 0 for d, x in zip(days, R.threshold_signal(rs, rb))}
    idx = [d for d in days if "2021" <= d[:4] < R.END]; s = [st[d] for d in idx]
    for nm, T in sets.items():
        def gap(q):
            m = dict(zip(idx, q))
            a = [t["pnl_pct"] for t in T if m.get(t["t"][:10])]; b = [t["pnl_pct"] for t in T if not m.get(t["t"][:10])]
            return statistics.fmean(a) - statistics.fmean(b) if a and b else 0.0
        real = gap(s); other = [gap(s[-k:] + s[:-k]) for k in range(21, len(s) - 21)]
        on = [t for t in T if st.get(t["t"][:10])]; off = [t for t in T if not st.get(t["t"][:10])]
        print(f"{nm}: on n={len(on)} pf={pf(on)} off n={len(off)} pf={pf(off)} | avg gap {real:.2f}%, beats {100 * sum(o < real for o in other) / len(other):.1f}% of shifts")

def tradable_checks():
    """lagged state, the tilt as a 4th flag inside the live 0.5-1.5 clip, paper-sample vs later years, month bootstrap."""
    days, rs, rb = R.load()
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < R.END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if "2021" <= t["t"][:4] < R.END]
    th = R.threshold_signal(rs, rb); st = {d: x < 0 for d, x in zip(days, th)}
    lag = {days[i]: th[i - 1] < 0 for i in range(1, len(days))}
    base = {(t["sym"], t["t"]): t["pnl_pct"] for t in flat}
    def mult(t, state): return 1.25 if state.get(t["t"][:10]) else 0.75
    def clipped(t, state):
        p = base[(t["sym"], t["t"])]; m = t["pnl_pct"] / p if p else 1.0
        # the live stack is already clipped; multiply by the new flag and clip again to the same 0.5-1.5 range
        return dict(t, pnl_pct=p * min(1.5, max(0.5, m * mult(t, state))))
    taken = lab.portfolio(live, **challenger.DEF_PORT)["trades"]
    def line(nm, T):
        def s(v): return lab.research.stat(v)["pf_pct"] if v else None
        eq = 1.0; peak = 1.0; dd = 0.0
        for t in sorted(T, key=lambda t: t["t_exit"]):
            eq *= 1 + t["pnl_pct"] / 1000; peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
        print(f"  {nm:34} pf={s(T)} ret={100 * (eq - 1):.1f} dd={100 * dd:.1f} | to 2023-03: {s([t for t in T if t['t'][:10] <= R.PAPER_END])}  after: {s([t for t in T if t['t'][:10] > R.PAPER_END])} | "
              + " ".join(str(s([t for t in T if t['t'][:4] == y])) for y in ("2021", "2022", "2023", "2024", "2025")))
    line("champion", taken)
    line("x1.25/0.75 same-day", [dict(t, pnl_pct=t["pnl_pct"] * mult(t, st)) for t in taken])
    line("x1.25/0.75 previous close", [dict(t, pnl_pct=t["pnl_pct"] * mult(t, lag)) for t in taken])
    line("4th flag, clip 0.5-1.5, same-day", [clipped(t, st) for t in taken])
    line("4th flag, clip 0.5-1.5, prev close", [clipped(t, lag) for t in taken])
    for nm, state in (("same-day", st), ("previous close", lag)):
        for part, sel in (("to 2023-03", lambda t: t["t"][:10] <= R.PAPER_END), ("after", lambda t: t["t"][:10] > R.PAPER_END), ("all", lambda t: True)):
            T = [t for t in taken if sel(t)]
            on = [t for t in T if state.get(t["t"][:10])]; off = [t for t in T if not state.get(t["t"][:10])]
            print(f"  taken trades, {nm}, {part}: on n={len(on)} pf={pf(on)} | off n={len(off)} pf={pf(off)}")
        M = {}
        for t in taken: M.setdefault(t["t"][:7], []).append((state.get(t["t"][:10]), base[(t["sym"], t["t"])]))
        keys = list(M); rnd = random.Random(0); gaps = []
        for _ in range(4000):
            S = [x for k in rnd.choices(keys, k=len(keys)) for x in M[k]]
            a = [p for u, p in S if u]; b = [p for u, p in S if not u]
            if a and b: gaps.append(statistics.fmean(a) - statistics.fmean(b))
        gaps.sort()
        print(f"  month bootstrap ({nm}): flat avg gap 5..95% {gaps[len(gaps) // 20]:.2f}..{gaps[-len(gaps) // 20]:.2f}, share<=0 {sum(g <= 0 for g in gaps) / len(gaps):.3f}, months {len(keys)}")

if __name__ == "__main__":
    for step in (main, portfolio_placebo, slot_robustness, dedup_placebo, tradable_checks):
        step()
