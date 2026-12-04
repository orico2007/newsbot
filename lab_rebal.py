"""Lab run 140 (2026-12-04): pension "rebalancing pressure" signals (web idea: Harvey, Mazzoleni & Melone, "The Unintended
Consequences of Rebalancing", SSRN 5122748 / NBER w33554). A 60/40 stock/bond book that drifted overweight stocks is expected to
sell them. Threshold signal: stock weight minus 60%, averaged over rebalancing bands 0..2.5%. Calendar signal: stock weight minus
60% since the last month-end. Tested here on SPY and IEF daily closes (price only, no coupons or dividends) as (1) the paper's
stock-minus-bond position, (2) SPY alone, (3) a conditioner of the live mean-reversion setup. The paper's sample ends 2023-03-17,
so 2023-04..2025-12 is out of sample. 2026 sealed. Backtest only. Needs bars_cache/bars.json.gz and cross.json.gz."""
import statistics
from collections import defaultdict
import lab, sweep, challenger
import portfolio_test as PT

END, PAPER_END, TARGET = "2026", "2023-03-17", 0.6
BANDS = [k / 1000 for k in range(26)]          # 0.0% .. 2.5%

def drift(w, rs, rb):
    """stock weight after one day's returns (fractions)."""
    return w * (1 + rs) / (w * (1 + rs) + (1 - w) * (1 + rb))

def threshold_signal(rs, rb, bands=BANDS):
    """signal[t] = average over bands of (drifted weight at the close of t - target). A book that is outside its band at the
    close is reset to target before the next day's return. Uses returns up to t only."""
    W = [TARGET] * len(bands); out = []
    for a, b in zip(rs, rb):
        W = [drift(w, a, b) for w in W]
        out.append(sum(w - TARGET for w in W) / len(W))
        W = [TARGET if abs(w - TARGET) > d else w for w, d in zip(W, bands)]
    return out

def calendar_signal(days, rs, rb):
    """signal[t] = drifted weight since the last month-end close - target."""
    w = TARGET; out = []
    for i, (a, b) in enumerate(zip(rs, rb)):
        if i and days[i][:7] != days[i - 1][:7]: w = TARGET
        w = drift(w, a, b); out.append(w - TARGET)
    return out

def sign(x): return (x > 0) - (x < 0)

def month_pos(days):
    """per day: (position from month start 0.., sessions left in the month 0..). The last month of the data is incomplete,
    so its 'left' is None."""
    G = defaultdict(list)
    for i, d in enumerate(days): G[d[:7]].append(i)
    out = [None] * len(days); last = days[-1][:7]
    for m, ix in G.items():
        for k, i in enumerate(ix): out[i] = (k, None if m == last else len(ix) - 1 - k)
    return out

def calendar_position(days, cal, week=5):
    """position[t] decided at the close of t, earned on t+1. When t+1 is one of the last `week` sessions of its month:
    -sign(signal[t]). When t+1 is the first session of a month: +sign(signal[t-4]) (reversal). Else 0."""
    P = month_pos(days); out = [0] * len(days)
    for t in range(len(days) - 1):
        k, left = P[t + 1]
        if left is not None and left < week: out[t] = -sign(cal[t])
        elif k == 0 and t >= 4: out[t] = sign(cal[t - 4])
    return out

def returns(x): return [0.0] + [x[i] / x[i - 1] - 1 for i in range(1, len(x))]

def book(days, pos, r, cost_bp=1.0, legs=2, lag=0, a="2020", b=END):
    """daily returns (dates, fractions) of pos[t-lag] held over t+1; cost per unit of position change per leg."""
    out = []; prev = 0.0
    for t in range(lag, len(days) - 1):
        d = days[t + 1]
        if not a <= d < b: continue
        p = pos[t - lag]
        out.append((d, p * r[t + 1] - abs(p - prev) * legs * cost_bp / 1e4)); prev = p
    return out

def summ(x):
    v = [r for _, r in x]
    eq = peak = 1.0; dd = 0.0
    for r in v:
        eq *= 1 + r; peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
    sd = statistics.pstdev(v) if len(v) > 1 else 0
    gain = sum(r for r in v if r > 0); loss = -sum(r for r in v if r < 0)
    return dict(n=len(v), ret=100 * (eq - 1), dd=100 * dd, sharpe=statistics.fmean(v) / sd * 252 ** .5 if sd else 0.0,
                pf=gain / loss if loss else 0.0)

def show(name, x):
    S = summ(x)
    parts = [("paper", [p for p in x if p[0] <= PAPER_END]), ("oos", [p for p in x if p[0] > PAPER_END]),
             ("L12", [p for p in x if p[0] >= "2025"])]
    ys = " ".join(f"{y}:{summ([p for p in x if p[0][:4] == y])['sharpe']:+.1f}" for y in ("2020", "2021", "2022", "2023", "2024", "2025"))
    print(f"{name:40} ret={S['ret']:7.1f} dd={S['dd']:5.1f} sh={S['sharpe']:+.2f} pf={S['pf']:.2f} | "
          + " ".join(f"{k} sh={summ(v)['sharpe']:+.2f}" for k, v in parts) + " | " + ys)

def shift_rank(days, pos, r, a="2020", b=END):
    """placebo: share of circular shifts (>= 21 sessions) of the position series with a LOWER gross Sharpe than the real one."""
    idx = [t for t in range(len(days) - 1) if a <= days[t + 1] < b]
    p = [pos[t] for t in idx]; rr = [r[t + 1] for t in idx]; n = len(p)
    def sh(q):
        v = [x * y for x, y in zip(q, rr)]
        sd = statistics.pstdev(v)
        return statistics.fmean(v) / sd if sd else 0.0
    real = sh(p); other = [sh(p[-k:] + p[:-k]) for k in range(21, n - 21)]
    return 100 * sum(o < real for o in other) / len(other)

def load():
    spy = {x["t"][:10]: x["c"] for x in lab.load_bars()["SPY"]}
    ief = {x["t"][:10]: x["c"] for x in lab.load_bars("bars_cache/cross.json.gz")["IEF"]}
    days = sorted(set(spy) & set(ief))
    return days, returns([spy[d] for d in days]), returns([ief[d] for d in days])

def conditioner(days, state):
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if "2021" <= t["t"][:4] < END]
    def row(name, T):
        P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
        def pf(v): return lab.research.stat(v)["pf_pct"] if v else None
        print(f"  {name:36} n={P['n']:4} win={P['win']} pf={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']} L12={pf([t for t in tt if t['t'][:4] == '2025'])} | "
              + " ".join(f"{pf(v)}({len(v)})" for v in ([t for t in tt if t["t"][:4] == y] for y in ("2021", "2022", "2023", "2024", "2025"))))
    row("champion (tilted)", live); row("flat reference", flat)
    for name, st in state.items():
        on = [t for t in flat if st.get(t["t"][:10]) is True]; off = [t for t in flat if st.get(t["t"][:10]) is False]
        print(f"-- {name}")
        row("only when on", on); row("only when off", off)
        row("champion size x1.25 on / x0.75 off", [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if st.get(t["t"][:10]) else 0.75)) for t in live])
    return live

def main():
    days, rs, rb = load()
    print("data", days[0], "->", days[-1], "(2026 dropped)")
    th = threshold_signal(rs, rb); cal = calendar_signal(days, rs, rb)
    pt = [-x / 0.015 for x in th]; pc = calendar_position(days, cal)
    comb = [(a + b) / 2 for a, b in zip(pt, pc)]
    spread = [a - b for a, b in zip(rs, rb)]
    print("mean |threshold position|", round(statistics.fmean(abs(x) for x in pt), 2))
    sig = {"threshold": pt, "calendar": pc, "combined (primary)": comb}
    print("== stock minus bond (SPY-IEF), 1bp per leg per unit traded")
    for name, p in sig.items():
        show(name, book(days, p, spread))
        show("  cost 5bp", book(days, p, spread, cost_bp=5))
        show("  one day late", book(days, p, spread, lag=1))
        print(f"  placebo rank all {shift_rank(days, p, spread):.0f}%  oos {shift_rank(days, p, spread, a=PAPER_END + 'z'):.0f}%")
    print("== SPY only")
    show("SPY buy and hold", book(days, [1] * len(days), rs, legs=1))
    for name, p in sig.items():
        show(name + " long/short", book(days, p, rs, legs=1))
        show(name + " 1 + position, clipped 0..1", book(days, [min(1, max(0, 1 + x)) for x in p], rs, legs=1))
        print(f"  placebo rank (long/short) all {shift_rank(days, p, rs):.0f}%")
    print("== conditioner of the live setup (state known at the signal day's close)")
    live = conditioner(days, {"threshold: stocks underweight (funds buy)": {d: x > 0 for d, x in zip(days, pt)},
                              "combined position > 0": {d: x > 0 for d, x in zip(days, comb)},
                              "calendar: month-to-date stocks lag bonds": {d: x < 0 for d, x in zip(days, cal)}})
    P = lab.portfolio(live, **challenger.DEF_PORT); mc = defaultdict(float); ms = defaultdict(float)
    for t in P["trades"]: mc[t["t_exit"][:7]] += challenger.DEF_PORT["size_pct"] * t["pnl_pct"] / 10000
    for d, r in book(days, comb, spread, a="2021"): ms[d[:7]] += r
    M = sorted(ms); a = [mc.get(m, 0.0) for m in M]; b = [ms[m] for m in M]
    print("monthly correlation champion vs primary spread:", round(statistics.correlation(a, b), 2))
    for k in (0, 0.25, 0.5):
        x = [(m, mc.get(m, 0.0) + k * ms[m]) for m in M]
        v = [r for _, r in x]; eq = peak = 1.0; dd = 0.0
        for r in v:
            eq *= 1 + r; peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
        print(f"  champion + {k:.2f} x spread: ret={100 * (eq - 1):.1f}% mdd={100 * dd:.1f}% sharpe={statistics.fmean(v) / statistics.pstdev(v) * 12 ** .5:.2f} "
              + " ".join(f"{y}:{100 * sum(r for m, r in x if m[:4] == y):+.1f}" for y in ("2021", "2022", "2023", "2024", "2025")))

if __name__ == "__main__":
    main()
