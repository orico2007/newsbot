"""Lab run 165 (2026-12-08): put the champion's IDLE CASH into SPY OVERNIGHT only (buy at the close, sell at the next open).
Own idea (no web source this run; run 164 was web). Backtest only, nothing here touches live trading.

PRIMARY (fixed before the first run): on day i, if SPY > its 200d SMA and SPY's day IBS = (c-l)/(h-l) < 0.3, put the
cash the champion is not using (1 - 10% x open positions) into SPY at the close c[i] and sell at the next open o[i+1].
Cost 0.05% per side (lab default); 0.01% per side shown as a low-cost check (SPY spread is ~0.01%; MOC/MOO orders).
Champion = challenger.live_like (live filters + size tilt), 10% x 12, 4/day. Entries/nights 2021-2025; 2026 sealed.
Champion P&L is booked on exit date (as lab_cashspy.py); overlay P&L on the morning it is closed.
"""
import datetime, statistics
from collections import defaultdict
import lab, sweep, challenger
import portfolio_test as PT

START, END = "2021-01-01", "2026-01-01"

def spy_arrays(spy):
    d = [x["t"][:10] for x in spy]; o = [x["o"] for x in spy]; h = [x["h"] for x in spy]
    l = [x["l"] for x in spy]; c = [x["c"] for x in spy]
    sma = [None] * len(c)
    for i in range(200, len(c)): sma[i] = sum(c[i - 199:i + 1]) / 200
    ibs = [(c[i] - l[i]) / (h[i] - l[i]) if h[i] > l[i] else .5 for i in range(len(c))]
    return d, o, h, l, c, sma, ibs

CONDS = {
    "always": lambda i, A: True,
    "SPY>200d": lambda i, A: A["sma"][i] is not None and A["c"][i] > A["sma"][i],
    "PRIMARY IBS<0.3 & SPY>200d": lambda i, A: A["sma"][i] is not None and A["c"][i] > A["sma"][i] and A["ibs"][i] < .3,
    "IBS<0.3, no gate": lambda i, A: A["ibs"][i] < .3,
    "IBS<0.2 & SPY>200d": lambda i, A: A["sma"][i] is not None and A["c"][i] > A["sma"][i] and A["ibs"][i] < .2,
    "SPY down day & SPY>200d": lambda i, A: A["sma"][i] is not None and A["c"][i] > A["sma"][i] and A["c"][i] < A["c"][i - 1],
    "placebo IBS>0.7 & SPY>200d": lambda i, A: A["sma"][i] is not None and A["c"][i] > A["sma"][i] and A["ibs"][i] > .7,
}

def open_count(taken, d):
    idx = {x: i for i, x in enumerate(d)}; n = defaultdict(int)
    for t in taken:
        a, b = idx.get(t["t"][:10]), idx.get(t["t_exit"][:10])
        if a is None or b is None: continue
        for k in range(a, b): n[k] += 1          # held over the night k -> k+1
    return n

def series(taken, A, cond, slip, size=10.0, champ=True, overlay=True):
    d = A["d"]; ex = defaultdict(float); nights = []
    if champ:
        for t in taken: ex[t["t_exit"][:10]] += size / 100 * t["pnl_pct"] / 100
    n = open_count(taken, d) if champ else defaultdict(int)
    rets = []
    for i in range(1, len(d)):
        if not (START <= d[i] < END): continue
        r = ex.get(d[i], 0.0)
        j = i - 1
        if overlay and cond is not None and j >= 200 and d[j] >= START and cond(j, A):
            cash = max(0.0, 1 - size / 100 * n.get(j, 0))
            g = A["o"][i] / A["c"][j] - 1 - 2 * slip / 100
            nights.append((d[i], g)); r += cash * g
        rets.append((d[i], r))
    return rets, nights

def stats(rets):
    eq = pk = 1.0; mdd = 0.0; yr = defaultdict(lambda: 1.0); m = defaultdict(float)
    for d, r in rets:
        eq *= 1 + r; pk = max(pk, eq); mdd = max(mdd, (pk - eq) / pk * 100); yr[d[:4]] *= 1 + r; m[d[:7]] += r
    ms = list(m.values()); sh = statistics.mean(ms) / statistics.pstdev(ms) * 12 ** .5 if statistics.pstdev(ms) else 0
    mpf = sum(x for x in ms if x > 0) / max(1e-9, -sum(x for x in ms if x < 0))
    return dict(ret=round((eq - 1) * 100, 1), dd=round(mdd, 1), sh=round(sh, 2), mpf=round(mpf, 2),
                yr={y: round((v - 1) * 100, 1) for y, v in sorted(yr.items())}, months=m)

def night_stats(nights):
    g = [x for _, x in nights]
    if not g: return dict(n=0)
    pf = sum(x for x in g if x > 0) / max(1e-9, -sum(x for x in g if x < 0))
    by = defaultdict(list)
    for d, x in nights: by[d[:4]].append(x)
    pfy = {y: round(sum(x for x in v if x > 0) / max(1e-9, -sum(x for x in v if x < 0)), 2) for y, v in sorted(by.items())}
    return dict(n=len(g), win=round(100 * sum(x > 0 for x in g) / len(g), 1), pf=round(pf, 2),
                avg=round(100 * statistics.mean(g), 3), pfy=pfy)

def corr(a, b):
    ks = sorted(set(a) | set(b)); x = [a.get(k, 0) for k in ks]; y = [b.get(k, 0) for k in ks]
    return round(statistics.correlation(x, y), 2)

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]
    d, o, h, l, c, sma, ibs = spy_arrays(spy); A = dict(d=d, o=o, h=h, l=l, c=c, sma=sma, ibs=ibs)
    PT.gate_ok = challenger.gate2
    T = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    P = lab.portfolio(T, **challenger.DEF_PORT); tk = [t for t in P["trades"] if t["t_exit"][:10] < END]
    print("champion n", P["n"], "PF", P["pf_pct"], "ret", P["ret_pct"], "dd", P["mdd"], "| SPY last", d[-1])
    base, _ = series(tk, A, None, 0); sb = stats(base)
    print("champion alone (daily series)", {k: v for k, v in sb.items() if k != "months"})
    nv = 0
    for slip in (0.05, 0.01):
        print(f"\n=== cost {slip}% per side ===")
        for nm, f in CONDS.items():
            nv += 1
            _, ng = series(tk, A, f, slip, champ=False)            # overlay alone, 100% of capital
            so = stats(_); ns = night_stats(ng)
            comb, _n = series(tk, A, f, slip); sc = stats(comb)
            ov, _ = series(tk, A, f, slip, champ=True); ovo = {k: sc["months"][k] - sb["months"].get(k, 0) for k in sc["months"]}
            early = [x for dd, x in ng if dd < "2024"]; late = [x for dd, x in ng if dd >= "2024"]
            pfe = night_stats([("0000", x) for x in early]).get("pf"); pfl = night_stats([("0000", x) for x in late]).get("pf")
            print(f"{nm:30} nights {ns['n']:4} win {ns.get('win')} PF {ns.get('pf')} avg% {ns.get('avg')} | 100%-alone ret {so['ret']} dd {so['dd']}"
                  f" | early/late PF {pfe}/{pfl} | PF/yr {ns.get('pfy')}")
            print(f"{'':30} + champion: ret {sc['ret']} dd {sc['dd']} sharpe {sc['sh']} mPF {sc['mpf']} yr {sc['yr']} | corr(overlay, champ) {corr(ovo, sb['months'])}")
    # SPY buy-and-hold over the same window, for scale
    bh = [(d[i], c[i] / c[i - 1] - 1) for i in range(1, len(d)) if START <= d[i] < END]
    print("\nSPY buy&hold", {k: v for k, v in stats(bh).items() if k != "months"})
    print("variants tried:", nv, "(7 conditions x 2 cost levels); 2026 sealed")
