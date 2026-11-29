"""Lab run 92 (2026-11-29): short-term momentum among high-turnover stocks (Medhat & Schmeling, "Short-term Momentum", RFS 2022).
Sources: https://alphaarchitect.com/short-term-momentum/ , https://repec.cepr.org/repec/cpr/ceprdp/DP15857.pdf
Daily-bar translation. The cache has no shares outstanding, so turnover is PROXIED by abnormal volume
(mean volume of the formation month / mean volume of the 252 sessions before it). That is a deviation from the paper.
Monthly: on the last session of a month sort non-ETF stocks by the month's return, take the top quintile, then split that group
by abnormal volume. Buy at that close, hold to the next month-end close, 4 ATR stop. Backtest only."""
import datetime, random, statistics
from collections import defaultdict
import lab, sweep, challenger, market, research
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg

NON_STOCKS = set(market.SECTORS) | set(market.SECTOR_OF.values()) | {"SPY", "QQQ", "IWM", "DIA", "VIXY", "XBI"}
SLEEVE_PORT = dict(size_pct=10, max_pos=10, per_day=10)

def month_ends(dates):
    """last session of every COMPLETE month: the final month in the data is dropped because it may be partial."""
    last = {}
    for d in sorted(dates): last[d[:7]] = d
    return [last[m] for m in sorted(last)][:-1]

def abn_volume(v, i, form=21, base=252):
    if i - form - base + 1 < 0: return None
    prior = v[i - form - base + 1:i - form + 1]
    b = sum(prior) / len(prior)
    return sum(v[i - form + 1:i + 1]) / form / b if b > 0 else None

def pick(cands, ret_frac=0.2, vol_side="high", vol_frac=0.5, tail="winner"):
    """conditional sort: first by month return (keep the winner or loser tail), then by abnormal volume inside it.
    cands: list of dicts with 'ret' and 'av'. vol_side None keeps the whole return tail."""
    if not cands: return []
    s = sorted(cands, key=lambda x: x["ret"], reverse=tail == "winner")
    s = s[:max(1, round(len(s) * ret_frac))]
    if vol_side is None: return s
    s = sorted(s, key=lambda x: x["av"], reverse=vol_side == "high")
    return s[:max(1, round(len(s) * vol_frac))]

def panel(AS, ctx, ends, gate=True, skip=0, no_fin=False):
    """{(entry date, next month-end): [candidate]}; candidate return trade is simulated up front so random controls can reuse it."""
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    out = {}
    for d, nx in zip(ends, ends[1:]):
        if d < "2021-01" or (gate and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s, A in AS.items():
            if s in NON_STOCKS or (no_fin and market.SECTOR_OF.get(s) == "XLF"): continue
            i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < 273: continue
            av = abn_volume(A["v"], i - skip)
            if av is None: continue
            r = sim(A, i, "long", 4.0, "none", k - i)
            if not r: continue
            ret = A["c"][i - skip] / A["c"][i - 21] - 1
            r.update(sym=s, t_exit=r["te"], side="long", rule="stmom", ret=ret, av=av)
            c.append(r)
        out[(d, nx)] = c
    return out

def sleeve(P, **kw):
    T = []
    for key, c in sorted(P.items()):
        for t in pick(c, **kw):
            T.append(dict(t, score=t["av"] if kw.get("vol_side", "high") == "high" else -t["av"]))
    return T

def excess(P, **kw):
    """per-month mean pick return minus the equal-weight mean of every eligible stock over the same month (removes market and survivor drift)."""
    out = {}
    for (d, _), c in sorted(P.items()):
        p = pick(c, **kw)
        if p: out[d] = statistics.mean(t["pnl_pct"] for t in p) - statistics.mean(t["pnl_pct"] for t in c)
    return out

def tstat(x):
    return statistics.mean(x) / (statistics.stdev(x) / len(x) ** .5) if len(x) > 2 else 0.0

def show_excess(name, ex):
    def f(lo, hi):
        v = [e for d, e in ex.items() if lo <= d[:4] <= hi]
        return f"{statistics.mean(v):+.2f}%/m t={tstat(v):+.2f} (n={len(v)})" if len(v) > 2 else "-"
    by = {y: round(statistics.mean([e for d, e in ex.items() if d[:4] == y]), 2) for y in sorted({d[:4] for d in ex})}
    print(f"  excess {name:38} all {f('2021','2026')} | 21-23 {f('2021','2023')} | 24-25 {f('2024','2025')} | {by}")

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); last = raw["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2
    ends = month_ends(AS["SPY"]["t"] if "SPY" in AS else sweep.build(raw["SPY"])["t"])
    B = breadth_series(AS); F = feats(AS)
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    live = []
    for t in PT.gen(AS, ctx, challenger.ruleset()):
        d = t["t"][:10]; i = IX[t["sym"]].get(d)
        if i is None or i < 65 or B.get(d, (0, 0))[0] < .10: continue
        v = challenger.vol60(AS[t["sym"]], i)
        if v is not None and v >= 1.75 and zreg(AS[t["sym"]], i, 20) < -1.5:
            live.append(dict(t, score=-F.get((t["sym"], t["t"]), {}).get("m3", 0)))
    print("data through", last, "| month-ends", ends[0], "->", ends[-1])
    row("LIVE ref", live, challenger.DEF_PORT, cut)
    G = panel(AS, ctx, ends); NG = panel(AS, ctx, ends, gate=False)
    SK = panel(AS, ctx, ends, skip=3); NF = panel(AS, ctx, ends, no_fin=True)
    print("eligible stocks per month (median):", statistics.median(len(c) for c in G.values()), "months gated-in:", len(G), "of", len(NG))
    V = [("V1 winners q5 x HIGH vol, gate", G, {}),
         ("V2 winners q5 x HIGH vol, no gate", NG, {}),
         ("V3 winners x HIGH vol, skip 3d, gate", SK, {}),
         ("V4 winners x HIGH vol, no financials", NF, {}),
         ("C1 winners x LOW vol (paper: worse)", G, dict(vol_side="low")),
         ("C2 all winners q5 (plain 1m mom)", G, dict(vol_side=None)),
         ("C3 losers x LOW vol (paper: reversal)", G, dict(tail="loser", vol_side="low")),
         ("C4 losers x HIGH vol", G, dict(tail="loser", vol_side="high"))]
    S = {}
    for name, P, kw in V:
        T = sleeve(P, **kw); S[name] = T
        row(name, T, SLEEVE_PORT, cut)
        show_excess(name, excess(P, **kw))
    print("variants tried:", len(V))
    print("\n-- combined with LIVE (shared 12 slots, 4 new/day)")
    for name in list(S)[:3]:
        row("LIVE + " + name, live + S[name], challenger.DEF_PORT, cut)
    print("\n-- random-pick placebo: same months, same number of picks, 1000 draws (same simulator)")
    for name, P, kw in V[:3]:
        real = lab.portfolio(S[name], **SLEEVE_PORT); res = []
        for k in range(1000):
            rng = random.Random(k); T = []
            for key, c in sorted(P.items()):
                n = len(pick(c, **kw))
                T += [dict(t, score=rng.random()) for t in rng.sample(c, min(n, len(c)))]
            r = lab.portfolio(T, **SLEEVE_PORT); res.append((r["pf_pct"], r["ret_pct"], r["mdd"]))
        for j, (lab_, key) in enumerate((("PF", "pf_pct"), ("return", "ret_pct"), ("maxDD", "mdd"))):
            v = sorted(x[j] for x in res)
            print(f"  {name} {lab_}: real {real[key]} | random p5 {v[50]} med {v[500]} p95 {v[950]} | real beats {100*sum(real[key]>x for x in v)/len(v):.0f}% of draws")
    # daily mark-to-market drawdown (lab.portfolio only counts realized exits) and monthly correlation with LIVE
    from lab_smallacct import simulate, stats
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    cal = [d for d in raw and sweep.build(raw["SPY"])["t"] if d >= "2021-01"]
    print("\n-- dollar simulator, $100k, daily mark-to-market DD")
    def mtm(name, T, **k):
        T = [dict(t, px=closes[t["sym"]][t["t"]]) for t in T]
        R = simulate(T, closes, cal, cash0=1e5, whole=False, **k); s = stats(R, cut)
        print(f"  {name:42} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in R["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [b / a - 1 for a, b in zip(vals, vals[1:])]
    a = mtm("LIVE", live, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    for name in list(S)[:3]:
        b = mtm(name, S[name], size_pct=10, max_pos=10, per_day=10, gross_pct=100)
        mtm("LIVE + " + name, live + S[name], size_pct=10, max_pos=12, per_day=4, gross_pct=100)
        print(f"  monthly corr LIVE vs {name}: {statistics.correlation(a, b):.2f}")
    mtm("C2 all winners", S["C2 all winners q5 (plain 1m mom)"], size_pct=10, max_pos=10, per_day=10, gross_pct=100)
