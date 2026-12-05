"""Lab run 142: "momentum turning points" market states (web idea: Goulding, Harvey & Mazzoleni, JFE 2023) as gate / size
rule for the live mean-reversion setup. slow = sign of the 12-month return, fast = sign of the 1-month return of SPY;
Bull(+,+), Correction(+,-), Bear(-,-), Rebound(-,+). Primary = monthly form (last completed month-end), secondary = daily form
(252d / 21d). Rules fixed before the first run. 2021-25 only; 2026 sealed. Price only (no T-bill). Backtest only."""
import statistics

NAMES = {(True, True): "Bull", (True, False): "Correction", (False, False): "Bear", (False, True): "Rebound"}

def state(slow_ret, fast_ret):
    return NAMES[(slow_ret >= 0, fast_ret >= 0)]

def monthly_states(days, closes):
    """{day: state read from month-end closes of months strictly BEFORE the day's month} (no look-ahead)."""
    ends = {}
    for d, c in zip(days, closes): ends[d[:7]] = c
    months = sorted(ends); by_month = {}
    for k in range(13, len(months)):
        w = [ends[months[j]] for j in range(k - 13, k)]
        r = [b / a - 1 for a, b in zip(w, w[1:])]
        by_month[months[k]] = state(sum(r) / 12, r[-1])
    return {d: by_month[d[:7]] for d in days if d[:7] in by_month}

def daily_states(days, closes, slow=252, fast=21):
    """{day: state at that close}."""
    return {days[i]: state(closes[i] / closes[i - slow] - 1, closes[i] / closes[i - fast] - 1) for i in range(slow, len(days))}

def tilt4(base, tilted, st, hi=1.25, lo=0.75, good=("Bull", "Rebound")):
    """add the state as a 4th flag inside the live 0.5-1.5 clip (base = flat trades, tilted = the same with the live tilt)."""
    out = []
    for b, t in zip(base, tilted):
        m = t["pnl_pct"] / b["pnl_pct"] if b["pnl_pct"] else 1.0
        m = min(1.5, max(0.5, m * (hi if st.get(b["t"][:10]) in good else lo)))
        out.append(dict(b, pnl_pct=b["pnl_pct"] * m))
    return out

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    spy = lab.load_bars()["SPY"]; days = [b["t"][:10] for b in spy]; c = [b["c"] for b in spy]
    M, D = monthly_states(days, c), daily_states(days, c)
    above = {d[:10]: v for d, v in ctx["a200"].items()}
    span = lambda T, a="2021", b="2025": [t for t in T if a <= t["t"][:4] <= b and t["t_exit"][:4] <= "2025"]
    flat = span(challenger.live_like(AS, ctx, tilt=False)); live = span(challenger.live_like(AS, ctx))
    nog = span(challenger.live_like(AS, ctx, tilt=False, gate=None))
    pf = lambda v: lab.research.stat(v)["pf_pct"] if v else None
    print("data through", days[-1], "| states known from", min(M), "(monthly)", min(D), "(daily)")

    print("\n== SPY next-day return by state (2021-25, price only)")
    for nm, S in (("monthly", M), ("daily", D)):
        for s in NAMES.values():
            r = [c[i + 1] / c[i] - 1 for i in range(len(c) - 1) if "2021" <= days[i + 1][:4] <= "2025" and S.get(days[i]) == s]
            if r: print(f"  {nm:7} {s:10} days={len(r):4} ann.ret={100 * 252 * statistics.fmean(r):+6.1f}% ann.vol={100 * 252 ** .5 * statistics.pstdev(r):5.1f}%")

    print("\n== mean-reversion signals by state (no SPY gate, flat size, all signals)")
    for nm, S in (("monthly", M), ("daily", D)):
        for s in NAMES.values():
            for side, up in (("SPY>200d", True), ("SPY<200d", False)):
                v = [t for t in nog if S.get(t["t"][:10]) == s and bool(above.get(t["t"][:10])) == up]
                if v:
                    print(f"  {nm:7} {s:10} {side} n={len(v):4} days={len({t['t'][:10] for t in v}):3} "
                          f"avg={statistics.fmean(t['pnl_pct'] for t in v):+.2f}% pf={pf(v)}")

    def row(name, T):
        P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
        ys = " ".join(f"{pf([t for t in tt if t['t'][:4] == y])}" for y in ("2021", "2022", "2023", "2024", "2025"))
        a = lab.portfolio(span(T, "2021", "2023"), **challenger.DEF_PORT); b = lab.portfolio(span(T, "2024"), **challenger.DEF_PORT)
        print(f"  {name:52} n={P['n']:4} win={P['win']} pf={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']} | 21-23 pf={a['pf_pct']} ret={a['ret_pct']} "
              f"| 24-25 pf={b['pf_pct']} ret={b['ret_pct']} | L12 {pf([t for t in tt if t['t'][:4] == '2025'])} | {ys}")

    print("\n== portfolio 10% x 12, 4/day (live size tilt unless said)")
    row("champion", live)
    tilted_nog = challenger.stack3cap(nog)
    for nm, S in (("monthly", M), ("daily", D)):
        st = lambda t, S=S: S.get(t["t"][:10])
        row(f"{nm}: replace gate with 'not Bear'", [t for t in tilted_nog if st(t) not in (None, "Bear")])
        row(f"{nm}: champion + skip Bear", [t for t in live if st(t) != "Bear"])
        row(f"{nm}: champion + Rebound entries below SPY 200d", [t for t in tilted_nog if above.get(t["t"][:10]) or st(t) == "Rebound"])
        row(f"{nm}: champion, only Bull", [t for t in live if st(t) == "Bull"])
        row(f"{nm}: champion, only Correction", [t for t in live if st(t) == "Correction"])
        row(f"{nm}: 4th size flag Bull/Rebound up", tilt4(flat, live, S))
        row(f"{nm}: 4th size flag Correction up (reverse)", tilt4(flat, live, S, good=("Correction",)))

if __name__ == "__main__":
    main()
