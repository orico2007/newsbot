"""Lab run 128 (2026-12-03): end-of-month reversal (web idea: Graziani, "Time Series Reversal: An End-of-the-Month Perspective").
Signal of month t = return from the close of the 4th Friday to the month's last close. Published as a monthly S&P 500 timing rule
(next month long if the signal is negative). Tested here (1) on SPY, (2) as a monthly stock sleeve (buy the 12 weakest end-of-month
stocks, hold one month), (3) as a conditioner / size tilt of the live mean-reversion setup. Placebo: the same-length window moved
earlier in the month. Holding months up to 2025-12 only (2026 sealed). Backtest only."""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import SLIP

TOP, END = 12, "2026"
SLEEVE_PORT = dict(size_pct=10, max_pos=12, per_day=12)

def fourth_friday(ym):
    first = datetime.date(int(ym[:4]), int(ym[5:7]), 1)
    return (first + datetime.timedelta(days=(4 - first.weekday()) % 7 + 21)).isoformat()

def month_windows(dates, shift=0):
    """one (start idx, end idx) of the signal window per COMPLETED month: last session <= 4th Friday -> last session of the month.
    shift moves both ends that many sessions earlier (placebo)."""
    out = {}
    for i in range(len(dates) - 1):
        if dates[i][:7] != dates[i + 1][:7]:
            ym = dates[i][:7]; ff = fourth_friday(ym); j = i
            while j >= 0 and dates[j] > ff: j -= 1
            a, b = j - shift, i - shift
            if j >= 0 and a >= 0 and dates[j][:7] == ym: out[ym] = (a, b, i)
    return out

def holding(dates, W):
    """[(signal month, entry idx = month-end, exit idx = next month-end, a, b)] for completed holding months before END."""
    ms = sorted(W); out = []
    for m, n in zip(ms, ms[1:]):
        if dates[W[n][2]][:4] < END: out.append((m, W[m][2], W[n][2], W[m][0], W[m][1]))
    return out

def spy_rule(dates, c, shift=0, cost=SLIP):
    """per holding month: (month, signal, next-month % return)."""
    return [(m, (c[b] / c[a] - 1) * 100, (c[x] / c[e] - 1) * 100) for m, e, x, a, b in holding(dates, month_windows(dates, shift))]

def book(rows, mode, cost=SLIP):
    """monthly % returns. mode: hold (buy and hold), long (long if signal<0 else cash), ls (short otherwise)."""
    out = []; prev = 0
    for _, s, r in rows:
        pos = 1 if mode == "hold" or s < 0 else (0 if mode == "long" else -1)
        out.append(pos * r - abs(pos - prev) * cost); prev = pos
    return out

def summ(x):
    eq = peak = 1.0; dd = 0
    for r in x:
        eq *= 1 + r / 100; peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
    sd = statistics.pstdev(x)
    return f"months={len(x)} ret={100 * (eq - 1):6.1f}% mdd={100 * dd:5.1f}% sharpe={statistics.fmean(x) / sd * 12 ** .5 if sd else 0:5.2f}"

def sleeve(AS, cal, shift=0, look=None, top=TOP, slip=SLIP, rank_high=False):
    """monthly stock sleeve. Rank by return over the signal window (or the last `look` sessions); buy the `top` weakest at the
    month-end close, sell at the next month-end close. Returns (trades, [(month, basket gross %, universe gross %)])."""
    W = month_windows(cal, shift); IX = {s: {x[:10]: i for i, x in enumerate(A["t"])} for s, A in AS.items()}
    T, rows = [], []
    for m, e, x, a, b in holding(cal, W):
        if look: a, b = e - look, e
        U = []
        for sym, A in AS.items():
            ia, ib, ie, ix = (IX[sym].get(cal[k]) if k >= 0 else None for k in (a, b, e, x))
            if None in (ia, ib, ie, ix): continue
            c = A["c"]
            U.append((c[ib] / c[ia] - 1, sym, ie, ix, (c[ix] / c[ie] - 1) * 100))
        if len(U) < 50: continue
        U.sort(reverse=rank_high); B = U[:top]
        rows.append((m, statistics.fmean(u[4] for u in B), statistics.fmean(u[4] for u in U)))
        for sig, sym, ie, ix, _ in B:
            c = AS[sym]["c"]; pnl = (c[ix] * (1 - slip / 100) / (c[ie] * (1 + slip / 100)) - 1) * 100
            T.append(dict(sym=sym, t=AS[sym]["t"][ie], te=AS[sym]["t"][ix], t_exit=AS[sym]["t"][ix], pnl_pct=pnl, R=pnl / 5,
                          held=ix - ie, side="long", score=-1000 - 100 * sig))   # negative: the champion keeps slot priority
    return T, rows

def excess(rows):
    out = []
    for nm, a, b in (("all", "0", "9"), ("21-23", "2021", "2023"), ("24-25", "2024", "2025")):
        x = [r[1] - r[2] for r in rows if a <= r[0][:4] <= b]
        t = statistics.fmean(x) / statistics.stdev(x) * len(x) ** .5
        out.append(f"{nm} {statistics.fmean(x):+.2f}%/mo (t={t:+.2f}, n={len(x)})")
    return " | ".join(out)

def prior_month(d, S):
    """value of the last completed month strictly before d's month."""
    ms = [m for m in S if m < d[:7]]
    return S[max(ms)] if ms else None

def pf(T): 
    g = sum(t["pnl_pct"] for t in T if t["pnl_pct"] > 0); l = -sum(t["pnl_pct"] for t in T if t["pnl_pct"] <= 0)
    return round(g / l, 2) if l else float("inf")

def show(name, T, port=challenger.DEF_PORT):
    P = lab.portfolio(T, **port); tt = P["trades"]
    sub = lambda a, b: pf([t for t in tt if a <= t["t"][:4] <= b])
    ys = {y: sub(y, y) for y in sorted({t["t"][:4] for t in tt})}
    print(f"{name:44} n={P['n']:4} win={P['win']:5} PF={P['pf_pct']:5} ret={P['ret_pct']:6} mdd={P['mdd']:4} | "
          f"21-23 {sub('2021','2023')} 24-25 {sub('2024','2025')} | L12(2025) {sub('2025','2025')} | {ys}")
    return P

def scale(T, mult):
    return [dict(t, pnl_pct=t["pnl_pct"] * m, R=t["R"] * m) for t, m in zip(T, mult)]

def alpha_beta(rows):
    """monthly OLS of basket on universe gross %: (alpha %/month, beta, t of alpha)."""
    y = [r[1] for r in rows]; x = [r[2] for r in rows]; n = len(y); mx, my = statistics.fmean(x), statistics.fmean(y)
    sxx = sum((v - mx) ** 2 for v in x); beta = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    al = my - beta * mx; se2 = sum((b - al - beta * a) ** 2 for a, b in zip(x, y)) / (n - 2)
    return al, beta, al / (se2 * (1 / n + mx * mx / sxx)) ** .5

def cycle(AS, cal, offset, look=5, step=21, top=TOP):
    """mean gross excess (%) of the `top` weakest `look`-session stocks over the universe, rebalanced every `step` sessions."""
    IX = {s: {x[:10]: i for i, x in enumerate(A["t"])} for s, A in AS.items()}; out = []
    for e in range(look + offset, len(cal) - step, step):
        x = e + step
        if cal[x][:4] >= END: break
        U = []
        for sym, A in AS.items():
            ia, ie, ix = IX[sym].get(cal[e - look]), IX[sym].get(cal[e]), IX[sym].get(cal[x])
            if None not in (ia, ie, ix): U.append((A["c"][ie] / A["c"][ia], (A["c"][ix] / A["c"][ie] - 1) * 100))
        if len(U) < 50: continue
        U.sort()
        out.append(statistics.fmean(u[1] for u in U[:top]) - statistics.fmean(u[1] for u in U))
    return statistics.fmean(out)

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    spy = lab.load_bars()["SPY"]; cal = [b["t"][:10] for b in spy]; c = [b["c"] for b in spy]

    print("== 1. SPY monthly timing (0.05% per side change)")
    for shift in (0, 5, 10, 15):
        rows = spy_rule(cal, c, shift)
        neg = [r for _, s, r in rows if s < 0]; pos = [r for _, s, r in rows if s >= 0]
        print(f"-- window moved {shift} sessions earlier{' (primary)' if not shift else ' (placebo)'}: next month after negative "
              f"{statistics.fmean(neg):+.2f}% (n={len(neg)}), after positive {statistics.fmean(pos):+.2f}% (n={len(pos)}); "
              f"corr={statistics.correlation([s for _, s, _ in rows], [r for _, _, r in rows]):+.2f}")
        for mode in ("hold", "long", "ls"):
            if mode == "hold" and shift: continue
            for nm, a, b in (("all", "0", "9"), ("21-23", "2021", "2023"), ("24-25", "2024", "2025")):
                sel = [r for r in rows if a <= r[0][:4] <= b]
                print(f"   {mode:5} {nm:6} {summ(book(sel, mode))}")

    print("\n== 2. stock sleeve: 12 weakest, hold one month")
    specs = [("EOM window (primary)", {}), ("placebo shift 5", dict(shift=5)), ("placebo shift 10", dict(shift=10)),
             ("placebo shift 15", dict(shift=15)), ("control: plain 21d reversal", dict(look=21)),
             ("control: plain 5d reversal", dict(look=5)), ("EOM winners (opposite side)", dict(rank_high=True))]
    sleeves = {}
    for nm, kw in specs:
        T, rows = sleeve(AS, cal, **kw); sleeves[nm] = T
        print(f"-- {nm}: gross excess over universe {excess(rows)}")
        show(nm, T, SLEEVE_PORT)

    print("\n== 2a. is it beta, and is month-end special? (gross)")
    for nm in ("EOM window (primary)", "control: plain 5d reversal"):
        rows = sleeve(AS, cal, **dict(specs)[nm])[1]
        for lab_, a, b in (("all", "0", "9"), ("21-23", "2021", "2023"), ("24-25", "2024", "2025")):
            al, be, t = alpha_beta([r for r in rows if a <= r[0][:4] <= b])
            print(f"{nm:28} {lab_:6} beta={be:.2f} alpha={al:+.2f}%/mo (t={t:+.2f})")
    cy = [cycle(AS, cal, k) for k in range(21)]
    me = statistics.fmean(r[1] - r[2] for r in sleeve(AS, cal, look=5)[1])
    print(f"5d reversal held 21 sessions, 21 start offsets: excess median {statistics.median(cy):+.2f}%/21d, range {min(cy):+.2f}..{max(cy):+.2f}; "
          f"month-end version {me:+.2f} beats {sum(v < me for v in cy)}/21")

    champ = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] < END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] < END]
    print("\n== 2b. combined with the champion (champion has priority; both 10%, 12 slots)")
    P = show("champion", champ)
    prim = sleeves["EOM window (primary)"]
    S = lab.portfolio(prim, **SLEEVE_PORT)
    port = dict(challenger.DEF_PORT, per_day=12)
    # the champion's own 4-per-day limit applies to its list; the sleeve adds up to 12 names on month-end days
    show("champion, per_day 12 (reference)", champ, port)
    C = show("champion + EOM sleeve, shared slots", [dict(t, score=t["score"] + 1000) for t in champ] + prim, port)
    ids = {(t["sym"], t["t"]) for t in champ}
    print(f"champion trades still taken when sharing slots: {sum((t['sym'], t['t']) in ids for t in C['trades'])}")
    def monthly(T):
        out = {}
        for t in T: out[t["t_exit"][:7]] = out.get(t["t_exit"][:7], 0) + t["pnl_pct"]
        return out
    a, b = monthly(P["trades"]), monthly(S["trades"]); ms = sorted(set(a) | set(b))
    print(f"monthly P&L correlation champion vs sleeve: {statistics.correlation([a.get(m, 0) for m in ms], [b.get(m, 0) for m in ms]):+.2f}")

    print("\n== 3. conditioner of the live setup: sign of the previous month's SPY end-of-month return")
    W = month_windows(cal); Ssig = {m: c[b] / c[a] - 1 for m, (a, b, _) in W.items()}
    show("live flat", flat)
    sg = [prior_month(t["t"], Ssig) for t in flat]
    show("only after negative SPY EOM", [t for t, s in zip(flat, sg) if s is not None and s < 0])
    show("only after positive SPY EOM", [t for t, s in zip(flat, sg) if s is not None and s >= 0])
    mult = [1.25 if s is not None and s < 0 else .75 for s in sg]
    show("flat x 1.25/0.75 (size-wtd)", scale(flat, mult))
    show("champion x 1.25/0.75 (size-wtd)", scale(champ, [1.25 if (prior_month(t["t"], Ssig) or 0) < 0 else .75 for t in champ]))

    print("\n== 3b. stock's own previous EOM return vs the universe median")
    IX = {s: {x[:10]: i for i, x in enumerate(A["t"])} for s, A in AS.items()}
    own = {}
    for m, (a, b, _) in W.items():
        r = {s: A["c"][IX[s][cal[b]]] / A["c"][IX[s][cal[a]]] - 1 for s, A in AS.items() if cal[a] in IX[s] and cal[b] in IX[s]}
        if len(r) >= 50:
            med = statistics.median(r.values()); own[m] = {s: v - med for s, v in r.items()}
    og = [(prior_month(t["t"], own) or {}).get(t["sym"]) for t in flat]
    show("stock EOM below median", [t for t, v in zip(flat, og) if v is not None and v < 0])
    show("stock EOM above median", [t for t, v in zip(flat, og) if v is not None and v >= 0])
    show("flat x 1.25 below / 0.75 above", scale(flat, [1.25 if v is not None and v < 0 else .75 for v in og]))

if __name__ == "__main__":
    main()
