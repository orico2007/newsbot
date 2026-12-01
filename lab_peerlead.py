"""Lab run 108 (2026-12-01): peer lead-lag / "connected-firm" momentum with PRICE-ONLY links (web idea).
Sources (read through a fetch agent): https://www.nber.org/system/files/working_papers/w25201/w25201.pdf (Ali & Hirshleifer, shared
analyst coverage; first ~40k characters verbatim, the rest summarised or not read), https://ideas.repec.org/a/oup/rfinst/v20y2007i4p1113-1138.html
(Hou 2007, abstract only). Paper: stocks whose LINKED firms did well last month earn more next month.
DEVIATIONS: no analyst data, so the links are a PROXY of my own: the 10 stocks whose SPY-residual daily returns correlated most with the
stock over the prior 252 sessions (positive only), weighted by that correlation. 126 current large caps, long-only. Backtest only.
Usage: python3 lab_peerlead.py [checks|final]"""
import datetime, random, statistics
from operator import mul
import lab, sweep, challenger, market
import portfolio_test as PT
import lab_filteraudit as FA
from sweep import sim
from lab_52wh import row
from lab_stmom import SLEEVE_PORT, tstat
from lab_salience import spearman, residual, pick, periods
from lab_cgo import setup, live_signals, show, book, upto, random_beats

LOOK, K, MIN_N = 252, 10, 60

def spy_series(): return sweep.build(lab.load_bars()["SPY"])

def unit(x):
    """demeaned, unit-length copy, so a dot product is a correlation; None if constant."""
    m = sum(x) / len(x); d = [v - m for v in x]; s = sum(map(mul, d, d)) ** .5
    return [v / s for v in d] if s > 0 else None

def residual_returns(r, mkt):
    """r minus its OLS fit on the market return (both lists, same dates)."""
    mx, my = sum(mkt) / len(mkt), sum(r) / len(r); dx = [v - mx for v in mkt]; v = sum(map(mul, dx, dx))
    b = sum(map(mul, dx, (y - my for y in r))) / v if v else 0.0
    return [y - my - b * x for y, x in zip(r, dx)]

def filled(idx, c, max_missing=0.05):
    """closes on a window of market sessions (idx: bar index or None); gaps carry the last close forward (the cache has a few
    holes). None if the first session is missing or more than max_missing of the window is."""
    if idx[0] is None or sum(i is None for i in idx) > max_missing * len(idx): return None
    out = []
    for i in idx: out.append(c[i] if i is not None else out[-1])
    return out

def top_peers(U, k=K):
    """U: sym -> unit vector. Returns sym -> [(peer, corr)] of the k highest positive correlations, self excluded."""
    syms = sorted(U); C = {s: [] for s in syms}
    for a, s in enumerate(syms):
        for t in syms[a + 1:]:
            c = sum(map(mul, U[s], U[t])); C[s].append((c, t)); C[t].append((c, s))
    return {s: [(t, c) for c, t in sorted(C[s], reverse=True)[:k] if c > 0] for s in syms}

def wavg(peers, val):
    w = sum(c for t, c in peers if t in val)
    return sum(c * val[t] for t, c in peers if t in val) / w if w else None

class Links:
    """per date: peers from data up to that date's close only."""
    def __init__(self, AS, IX, stocks, cal, spy, look=LOOK, k=K, raw=False):
        self.AS, self.IX, self.stocks, self.look, self.k, self.raw = AS, IX, sorted(stocks), look, k, raw
        self.spy = dict(zip(spy["t"], spy["c"]))
        self.cal = cal; self.at = {d: i for i, d in enumerate(cal)}; self.cache = {}
    def peers(self, d):
        if d in self.cache: return self.cache[d]
        j = self.at[d]; out = {}
        if j >= self.look:
            days = self.cal[j - self.look:j + 1]; sc = [self.spy[x] for x in days]
            mkt = [b / a - 1 for a, b in zip(sc, sc[1:])]; U = {}
            for s in self.stocks:
                px = filled([self.IX[s].get(x) for x in days], self.AS[s]["c"])
                if px is None: continue
                r = [b / a - 1 for a, b in zip(px, px[1:])]
                u = unit(r if self.raw else residual_returns(r, mkt))
                if u: U[s] = u
            if len(U) >= MIN_N: out = top_peers(U, self.k)
        self.cache[d] = out
        return out
    def ret(self, d, h):
        """sym -> its own h-session return ending on d."""
        out = {}
        for s in self.stocks:
            i = self.IX[s].get(d)
            if i is not None and i >= h: out[s] = (self.AS[s]["c"][i] / self.AS[s]["c"][i - h] - 1) * 100
        return out

def sector_ex_self(s, R):
    v = [R[t] for t in R if t != s and market.SECTOR_OF.get(t) == market.SECTOR_OF.get(s)]
    return sum(v) / len(v) if v and market.SECTOR_OF.get(s) else None

def panel(L, ends, ctx=None, form=21, start="2021-01"):
    """one cross-section per period (d, next d). ctx given = SPY>200d gate."""
    AS, IX = L.AS, L.IX; out = {}
    for d, nx in zip(ends, ends[1:]):
        if d < start or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        P = L.peers(d)
        if not P: continue
        R = L.ret(d, form); c = []
        for s in sorted(P):
            A = AS[s]; i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < 252: continue
            cs, ind = wavg(P[s], R), sector_ex_self(s, R)
            if cs is None: continue
            r = sim(A, i, "long", 4.0, "none", k - i)
            if not r: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="peerlead", i=i, next_cc=(A["c"][k] / A["c"][i] - 1) * 100,
                     cs=cs, own=R[s], gap=cs - R[s], ind=ind if ind is not None else sum(R.values()) / len(R),
                     mom=A["c"][i - 21] / A["c"][i - 252] - 1, sd=statistics.pstdev([A["c"][q] / A["c"][q - 1] - 1 for q in range(i - 20, i + 1)]))
            c.append(r)
        if len(c) < 20: continue
        for t, v in zip(c, residual([t["cs"] for t in c], *[[t[z] for t in c] for z in ("own", "mom", "ind", "sd")])): t["cs_res"] = v
        out[(d, nx)] = c
    return out

def weeks(cal):
    """last session of every complete ISO week."""
    last = {}
    for d in sorted(cal): last[tuple(datetime.date.fromisoformat(d[:10]).isocalendar())[:2]] = d
    return [last[w] for w in sorted(last)][:-1]

def feat(L, t, h):
    """(peer h-day return rank in the day's cross-section, peer return, peer minus own) at the signal close, or None."""
    d, s = t["t"], t["sym"]; P = L.peers(d)
    if s not in P: return None
    R = L.ret(d, h); V = {x: wavg(P[x], R) for x in P}; v = V.get(s)
    if v is None: return None
    vals = [x for x in V.values() if x is not None]
    G = [V[x] - R[x] for x in V if V[x] is not None and x in R]
    return (sum(x < v for x in vals) / len(vals), v, v - R[s], sum(x < v - R[s] for x in G) / len(G))

FILTERS = [("peer 21d rank>=.5", 21, lambda f: f[0] >= .5), ("peer 21d rank<.5", 21, lambda f: f[0] < .5),
           ("peer 21d return>0", 21, lambda f: f[1] > 0), ("peer 5d rank>=.5", 5, lambda f: f[0] >= .5),
           ("peer 5d rank<.5", 5, lambda f: f[0] < .5), ("21d gap (peers-own) rank>=.5", 21, lambda f: f[3] >= .5),
           ("5d gap (peers-own) rank>=.75", 5, lambda f: f[3] >= .75), ("5d gap (peers-own) rank<.75", 5, lambda f: f[3] < .75)]

SLEEVES = [("S1 high peer 21d return (primary)", "cs", True), ("S2 high peer return, residualised", "cs_res", True),
           ("S3 high gap peers-own", "gap", True), ("C1 control: sector ex-self 21d", "ind", True),
           ("C2 control: own 12-1 momentum", "mom", True), ("C3 control: low peer return", "cs", False)]

def per(d): return periods(d).replace("2021-26", "").split(" | all ")[0] + " | yrs " + periods(d).split(" | {")[1].rstrip("}")

def main():
    """screen: nothing dated 2026 is printed."""
    AS, ctx, last, IX, stocks, cal, ends = setup(); L = Links(AS, IX, stocks, cal, spy_series()); cut = "2025-01-01"   # 'L12' = calendar 2025
    NG = upto(panel(L, ends), "2025"); G = upto(panel(L, ends, ctx), "2025")
    print("data through", last, "| stocks", len(stocks), "| months", len(NG), "gated", len(G), "| first", min(NG)[0][:10], "| stocks/month", statistics.median(len(c) for c in NG.values()))
    d = max(NG)[0]
    for s in ("AAPL", "NVDA", "XOM", "JPM"): print(f"  peers {s} {d[:10]}:", ", ".join(f"{t} {c:.2f}" for t, c in L.peers(d).get(s, [])[:6]))
    print("\n-- A. next month, top quintile minus bottom quintile, % per month (t)")
    W = upto(panel(L, weeks(cal), form=5), "2025")
    for lbl, P in (("monthly, 21d formation (primary)", NG), ("weekly, 5d formation", W)):
        print(" [" + lbl + "]")
        for key in ("cs", "cs_res", "gap", "ind", "own", "mom"):
            hi = {d: statistics.mean(t["next_cc"] for t in pick(c, key, True)) - statistics.mean(t["next_cc"] for t in pick(c, key, False)) for (d, _), c in sorted(P.items())}
            ic = {d: spearman([t[key] for t in c], [t["next_cc"] for t in c]) for (d, _), c in P.items()}
            hl = per(hi) if P is NG else f"mean {statistics.mean(hi.values()):+.3f}%/wk t={tstat(list(hi.values())):+.1f} | " + " ".join(
                f"{y[2:]}:{statistics.mean(v for d, v in hi.items() if d[:4] == y):+.2f}" for y in sorted({d[:4] for d in hi}))
            print(f"  {key:7} H-L {hl} | IC {statistics.mean(ic.values()):+.3f} (t={tstat(list(ic.values())):+.1f})")
    live = FA.span(live_signals(AS, ctx), "2021", "2025")
    print("\n-- B. monthly sleeves, SPY>200d, top quintile, 10% x 10, 4 ATR stop (2021-25)")
    show("LIVE-like", live, cut)
    for nm, key, high in SLEEVES:
        T = book(G, key, high); show(nm, T, cut, SLEEVE_PORT)
        print("   random picks:", random_beats(T, G, key, high))
        if nm.startswith("S1"): show("LIVE + S1", live + T, cut)
    print("\n-- C. conditioner on LIVE-like stock trades 2021-25")
    base = [t for t in live if t["sym"] in stocks]
    show("LIVE-like, stocks only", base, cut)
    F = {h: {(t["sym"], t["t"]): feat(L, t, h) for t in base} for h in (5, 21)}
    show("CONTROL: LIVE-like, links available", [t for t in base if F[21][t["sym"], t["t"]]], cut)
    for nm, h, f in FILTERS:
        show(nm, [t for t in base if (x := F[h][t["sym"], t["t"]]) and f(x)], cut)

def thin(base, keep, draws=1000):
    """real filter against random subsets of the same size drawn from base: share beaten on PF and return."""
    real = FA.port(keep); res = []
    for n in range(draws):
        x = FA.port(random.Random(n).sample(base, len(keep))); res.append((x["pf_pct"] or 99, x["ret_pct"]))
    return (f"n={real['n']} PF {real['pf_pct']} ret {real['ret_pct']} | PF beats {sum(real['pf_pct'] > a for a, _ in res)*100/draws:.0f}% | "
            f"return beats {sum(real['ret_pct'] > b for _, b in res)*100/draws:.0f}%")

SPANS = (("2021", "2023"), ("2024", "2025"), ("2021", "2025"))

def checks():
    """POST-HOC controls (2021-25 only) for the one pattern in the screen: live signals do better when peers were WEAK over 21d
    (opposite of the paper's direction), and the weekly residualised sleeve."""
    AS, ctx, last, IX, stocks, cal, ends = setup(); spy = spy_series(); L = Links(AS, IX, stocks, cal, spy)
    live = FA.span(live_signals(AS, ctx), "2021", "2025")
    base = [t for t in live if t["sym"] in stocks and feat(L, t, 21)]
    def xrank(t, fn):
        R = L.ret(t["t"], 21); V = {x: fn(x, R) for x in R}; v = V[t["sym"]]; vals = [x for x in V.values() if x is not None]
        return None if v is None else sum(x < v for x in vals) / len(vals)
    VARS = [("peers k=10 look 252 (screened)", L), ("k=5", Links(AS, IX, stocks, cal, spy, k=5)), ("k=20", Links(AS, IX, stocks, cal, spy, k=20)),
            ("look 126", Links(AS, IX, stocks, cal, spy, look=126)), ("raw correlation", Links(AS, IX, stocks, cal, spy, raw=True))]
    keeps = [(nm, [t for t in base if (f := feat(M, t, 21)) and f[0] < .5]) for nm, M in VARS]
    keeps += [("control: OWN 21d rank<.5", [t for t in base if xrank(t, lambda x, R: R[x]) < .5]),
              ("control: SECTOR ex-self 21d rank<.5", [t for t in base if (r := xrank(t, sector_ex_self)) is not None and r < .5])]
    print("-- weak-peer filter (21d rank<.5) vs random thinning of the same size; base n =", len(base))
    for a, b in SPANS:
        B = FA.span(base, a, b); x = FA.port(B); print(f" {a}-{b}: base n={x['n']} PF {x['pf_pct']} ret {x['ret_pct']}")
        for nm, K_ in keeps: print(f"   {nm:36}", thin(B, FA.span(K_, a, b)))
    print("-- size tilt on top of the live (already tilted) sizes: weak-peer 1.25x else 0.75x (PF size-weighted)")
    tilted = challenger.stack3cap(live)
    weak = {(t["sym"], t["t"]) for t in keeps[0][1]}; have = {(t["sym"], t["t"]) for t in base}
    def tilt(T, W): return [dict(t, pnl_pct=t["pnl_pct"] * ((1.25 if (t["sym"], t["t"]) in W else .75) if (t["sym"], t["t"]) in have else 1.0)) for t in T]
    for a, b in SPANS:
        T = FA.span(tilted, a, b); x = FA.port(T); y = FA.port(tilt(T, weak)); res = []
        for n in range(1000):
            z = FA.port(tilt(T, set(random.Random(n).sample(sorted(have), len(weak))))); res.append((z["pf_pct"], z["ret_pct"]))
        print(f" {a}-{b}: champion PF {x['pf_pct']} ret {x['ret_pct']} DD {x['mdd']} -> +tilt PF {y['pf_pct']} ret {y['ret_pct']} DD {y['mdd']} | "
              f"vs random flags: PF beats {sum(y['pf_pct'] > u for u, _ in res)/10:.0f}% return beats {sum(y['ret_pct'] > v for _, v in res)/10:.0f}%")
    for nm, T in (("champion 2021-25", tilted), ("champion + weak-peer tilt 2021-25", tilt(tilted, weak))):
        row(nm, T, challenger.DEF_PORT, "2025-01-01")
    print("-- weekly sleeve, residualised peer 5d return, top quintile, hold 1 week, SPY>200d (2021-25)")
    G = upto(panel(L, weeks(cal), ctx, form=5), "2025")
    for nm, key in (("W1 high cs_res", "cs_res"), ("W2 high gap", "gap"), ("W3 control: own 12-1", "mom")):
        T = book(G, key, True); show(nm, T, "2025-01-01", SLEEVE_PORT); print("   random picks:", random_beats(T, G, key, True, draws=300))

def final():
    """opens 2026 only for the champion and the pre-set primary sleeve (S1); no filter passed on the early years."""
    from lab_smallacct import simulate, stats
    AS, ctx, last, IX, stocks, cal, ends = setup(); L = Links(AS, IX, stocks, cal, spy_series())
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    S1 = book(panel(L, ends, ctx), "cs")
    champ = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    print("data through", last)
    for nm, T, port in (("CHAMPION (tilted)", champ, challenger.DEF_PORT), ("LIVE-like flat", flat, challenger.DEF_PORT),
                        ("S1 high peer return", S1, SLEEVE_PORT), ("CHAMPION + S1", champ + S1, challenger.DEF_PORT), ("flat + S1", flat + S1, challenger.DEF_PORT)):
        row(nm, T, port, cut)
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if d >= "2021-01"]; M = {}
    for nm, T, n, k in (("flat", flat, 12, 4), ("S1", S1, 10, 10), ("flat + S1", flat + S1, 12, 4)):
        res = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, size_pct=10, max_pos=n, per_day=k, gross_pct=100)
        x = stats(res, cut); print(f"  mark-to-market {nm:10} n={x['n']} PF={x['pf']} ret={x['ret']} DD={x['mdd']} L12={x['l12']}")
        me = {}
        for d, v in res["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]; M[nm] = [b / a - 1 for a, b in zip(vals, vals[1:])]
    print("  monthly correlation flat vs S1:", round(statistics.correlation(M["flat"], M["S1"]), 2))

if __name__ == "__main__":
    import sys
    final() if "final" in sys.argv else checks() if "checks" in sys.argv else main()
