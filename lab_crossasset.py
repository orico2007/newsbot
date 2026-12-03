"""Lab run 126 (2026-12-03, daily round): cross-asset risk-off state (credit, bonds, gold, dollar) as a filter of the live
mean-reversion setup, and a bond/gold/dollar sleeve for SPY<200d. Rules fixed before the first run. 2026 sealed. Backtest only.
Needs bars_cache/bars.json.gz and bars_cache/cross.json.gz (price-only bars: dividends/coupons are not included)."""
import random, statistics
import lab, sweep, challenger, research
import portfolio_test as PT

def aligned(a, b):
    """date -> a close / b close on common dates."""
    B = {x["t"]: x["c"] for x in b}
    return [(x["t"][:10], x["c"] / B[x["t"]]) for x in a if x["t"] in B and B[x["t"]]]

def above_sma(series, n=50):
    """date -> value above its own n-day average, using values up to that date only."""
    v = [x for _, x in series]
    return {series[i][0]: v[i] > sum(v[i - n + 1:i + 1]) / n for i in range(n - 1, len(v))}

def change(series, n=20):
    """date -> % change over n days."""
    v = [x for _, x in series]
    return {series[i][0]: (v[i] / v[i - n] - 1) * 100 for i in range(n, len(v))}

def closes(bars): return [(x["t"][:10], x["c"]) for x in bars]

def conditions(cross, spy):
    """name -> {date: True when the state is 'risk on'}. Every value is known at that day's close."""
    cr = aligned(cross["HYG"], cross["IEF"]); g, s = change(closes(cross["GLD"])), change(closes(spy))
    return {
        "credit HYG/IEF above 50d": above_sma(cr),
        "credit HYG/IEF 20d > -1%": {d: v > -1 for d, v in change(cr).items()},
        "TLT above 50d": above_sma(closes(cross["TLT"])),
        "gold 20d <= SPY 20d": {d: g[d] <= s[d] for d in g if d in s},
        "dollar UUP 20d < +1%": {d: v < 1 for d, v in change(closes(cross["UUP"])).items()},
    }

def years(T): return {y: [t for t in T if t["t"][:4] == y] for y in ("2021", "2022", "2023", "2024", "2025")}
def pf(T): return research.stat(T)["pf_pct"] if T else None

def row(name, T):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    a = [t for t in tt if t["t"][:4] <= "2023"]; b = [t for t in tt if t["t"][:4] >= "2024"]
    print(f"{name:44} n={P['n']:4} win={P['win']:5} pf={P['pf_pct']:5} ret={P['ret_pct']:6} dd={P['mdd']:4} | 21-23 {pf(a)} 24-25 {pf(b)} | "
          + " ".join(f"{pf(v)}({len(v)})" for v in years(tt).values()))
    return P

def sleeve(cross, spy, pick, size=1.0, cost=0.05):
    """daily-rebalanced sleeve, active only after a close with SPY < 200d average. pick(date_index_map) returns held symbols.
    Returns {year: % return} for the sleeve at `size` of equity."""
    sc = closes(spy); up = above_sma(sc, 200)
    maps = {s: {d: i for i, (d, _) in enumerate(closes(cross[s]))} for s in pick}
    out, held = {}, None
    for k in range(len(sc) - 1):
        d, nxt = sc[k][0], sc[k + 1][0]
        if not "2021" <= nxt[:4] <= "2025" or d not in up: continue
        want = []
        if not up[d]:
            for s in pick:
                c = [x["c"] for x in cross[s]]; i = maps[s].get(d)
                if i is not None and i >= 99 and nxt in maps[s] and c[i] > sum(c[i - 99:i + 1]) / 100: want.append(s)
        r = 0.0
        for s in want:
            c = [x["c"] for x in cross[s]]; r += (c[maps[s][nxt]] / c[maps[s][d]] - 1) / len(pick)
        turn = len(set(want) ^ set(held or [])) / len(pick); held = want
        out[nxt[:4]] = out.get(nxt[:4], 0.0) + (r - turn * cost / 100) * size * 100
    return {y: round(v, 2) for y, v in out.items()}

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    spy = lab.load_bars()["SPY"]; cross = lab.load_bars("bars_cache/cross.json.gz")
    live = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] <= "2025"]
    live = [t for t in live if t["t"][:4] >= "2021"]
    print("data through", spy[-1]["t"][:10], "(2026 dropped)")
    row("LIVE ref", live)
    C = conditions(cross, spy)
    for name, st in C.items():
        on = [t for t in live if st.get(t["t"][:10]) is True]; off = [t for t in live if st.get(t["t"][:10]) is False]
        print(f"-- {name}  (signals on {len(on)}, off {len(off)})")
        row("  only when risk on", on); row("  only when risk off (complement)", off)
        tilted = [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if st.get(t["t"][:10]) else 0.75)) for t in live]
        row("  size 1.25 on / 0.75 off", tilted)
    print("-- bear-regime sleeve (SPY<200d, ETF above own 100d), % of equity per year at 100% sleeve size")
    for pick in (["TLT"], ["GLD"], ["UUP"], ["TLT", "GLD", "UUP"]):
        r = sleeve(cross, spy, pick); print(f"  {'+'.join(pick):14} total {round(sum(r.values()), 1):6} by year {r}")

if __name__ == "__main__":
    main()
