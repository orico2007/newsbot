"""Lab run 244 (2026-12-17): LEAD-LAG between stocks (web idea; grep of the log for lead-lag / network / customer found nothing).
Sources: Bennett, Cucuringu & Reinert, "Lead-lag detection and network clustering for multivariate time series with an
application to the US equity market" (https://ora.ox.ac.uk/objects/uuid:173a88b2-f00c-4346-8868-aabbd97ec8d7/files/dt722h970m):
60-day lead-lag matrix, top 20% of stocks = leaders, bottom 20% = followers, trade followers next day in the direction of the
leaders' mean return, hedged with SPY. Also Alpha Architect on cross-firm information flows
(https://alphaarchitect.com/2013/09/follow-the-leader-in-the-stock-market-it-works/). Daily-bar translation, unverified.
Rules fixed before the first run:
 A  the paper's hedged daily book with two scores (Levy area; lag-1 cross-correlation difference). Controls: the same
    followers traded on the sign of the whole universe's return, and 50 random leader / follower splits.
 B  long-only sleeves, SPY>200d, leaders up on the day: S1 buy followers (weakest day first), sell next close; S2 same,
    hold 5, stop 4 ATR; S3 leaders up over 5d but the follower down over 5d, close>SMA200, hold 5, stop 4 ATR.
 C  champion dips: skip by sign of the leaders' 1d / 5d return (4) or by the stock's own leader / follower half (2),
    pick on 2021-23, confirm 2024-25, then a 1.25x/0.75x tilt.
Entries 2021-2025 only; 2026 not used. Backtest only.
Usage: python3 lab_leadlag.py [DIR with SP500*.rda, see lab_oos_sp500.py]"""
import datetime, random, statistics, sys
import numpy as np
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_rsj import trade, placebo, tstat
from lab_retrace import tilt

W, FRAC = 60, 0.2

def leadness(R, kind="levy"):
    """R: W x N daily returns, oldest first. Score per stock, higher = leads the others more."""
    X = R - R.mean(0); sd = X.std(0); X = X / np.where(sd > 0, sd, 1)
    if kind == "levy":                      # M[i,j] = sum of i's path so far times j's next move
        C = np.vstack([np.zeros(X.shape[1]), np.cumsum(X, 0)[:-1]])
    else:                                   # M[i,j] = lag-1 cross-correlation, i before j
        C = np.vstack([np.zeros(X.shape[1]), X[:-1]])
    M = C.T @ X
    return (M - M.T).mean(1)

def split(score, frac=FRAC):
    o = np.argsort(score, kind="stable"); n = max(1, int(len(o) * frac))
    return o[-n:], o[:n]                    # leaders, followers

def matrix(closes):
    """common calendar -> (dates, symbols, returns D x N with NaN where missing)."""
    dates = sorted({d for ds, _ in closes.values() for d in ds}); ix = {d: i for i, d in enumerate(dates)}
    syms = sorted(closes); P = np.full((len(dates), len(syms)), np.nan)
    for j, s in enumerate(syms):
        for d, c in zip(*closes[s]): P[ix[d], j] = c
    R = np.full_like(P, np.nan); R[1:] = P[1:] / P[:-1] - 1
    return dates, syms, R

def days(R, kind):
    """yield (t, column indices with a full window, their leadness)."""
    for t in range(W, len(R)):
        ok = np.where(~np.isnan(R[t - W + 1:t + 1]).any(0))[0]
        if len(ok) >= 50: yield t, ok, leadness(R[t - W + 1:t + 1, ok], kind)

def book(dates, R, hedge, spans, label, nrand=50, cost_bp=2.0):
    """A: the hedged daily follower book; hedge[t] = benchmark return on day t (None = universe mean)."""
    print(f"\n=== A. hedged follower book, {label}: bp per day (t); net = minus {cost_bp} bp per unit traded")
    rng = [np.random.default_rng(n) for n in range(nrand)]
    for kind in ("levy", "lag1"):
        out, ctrl, rand = [], [], [[] for _ in rng]
        prev = None
        for t, ok, sc in days(R, kind):
            if t + 1 >= len(R): break
            ld, fl = split(sc); r, nx = R[t, ok], np.nan_to_num(R[t + 1, ok], nan=0.0)
            h = nx.mean() if hedge is None else hedge[t + 1]
            d = dates[t + 1][:4]
            sg = np.sign(r[ld].mean()); ex = nx[fl].mean() - h
            names = set(ok[fl].tolist())
            turn = 1.0 if prev is None else (2.0 if sg != prev[0] else 2 * len(names - prev[1]) / len(names))
            prev = (sg, names)
            out.append((d, sg * ex, sg * ex - turn * cost_bp / 1e4))
            ctrl.append((d, np.sign(r.mean()) * ex))
            for k, g in enumerate(rng):
                p = g.permutation(len(ok)); n = len(ld)
                rand[k].append((d, np.sign(r[p[:n]].mean()) * (nx[p[-n:]].mean() - h)))
        for a, b in spans:
            x = [v for d, v, _ in out if a <= int(d) <= b]; y = [v for d, _, v in out if a <= int(d) <= b]
            if not x: continue
            c = [v for d, v in ctrl if a <= int(d) <= b]
            rr = [statistics.mean([v for d, v in q if a <= int(d) <= b]) for q in rand]
            m = statistics.mean(x)
            print(f"  {kind:5} {a}-{b}: gross {1e4 * m:+6.2f} ({tstat(x):+.1f}) net {1e4 * statistics.mean(y):+6.2f} | market-sign control {1e4 * statistics.mean(c):+6.2f}"
                  f" | random splits mean {1e4 * statistics.mean(rr):+6.2f}, real beats {100 * sum(m > v for v in rr) / len(rr):.0f}%")

def main(data=None):
    AS, ctx = sweep.load_all(); bars = lab.load_bars(); spy = bars["SPY"]
    PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    END = "2026-01-01"; cut = "2025-01-01"
    closes = {s: ([d[:10] for d in A["t"]], list(A["c"])) for s, A in AS.items()}
    dates, syms, R = matrix(closes)
    n_end = sum(d < END for d in dates)
    sc = {b["t"][:10]: b["c"] for b in spy}
    hedge = [0.0] + [sc[b] / sc[a] - 1 if a in sc and b in sc else 0.0 for a, b in zip(dates, dates[1:])]
    print("data through", spy[-1]["t"][:10], "| stocks", len(syms), "| last day used", dates[n_end - 1])
    book(dates[:n_end], R[:n_end], hedge, [(2021, 2023), (2024, 2025), (2021, 2025)], "cache")
    if data:
        import lab_oos_sp500
        ld, lsy, LR = matrix(lab_oos_sp500.load(data)[0])
        a = next(i for i, d in enumerate(ld) if d >= "1989-09-01")
        book(ld[a:], LR[a:], None, [(1990, 1999), (2000, 2009), (2010, 2015)], "S&P 500 1990-2015", nrand=20)

    # per-date leader facts for the sleeves and the conditioner
    ix = {d: i for i, d in enumerate(dates)}; col = {s: j for j, s in enumerate(syms)}
    F = {}
    for t, ok, s in days(R[:n_end], "levy"):
        ld, fl = split(s); rank = np.argsort(np.argsort(s)) / (len(s) - 1)
        F[dates[t]] = (float(R[t, ok][ld].mean()), float(np.prod(1 + R[t - 4:t + 1, ok][:, ld], axis=0).mean() - 1),
                       {int(ok[k]) for k in fl}, {int(ok[k]): float(rank[k]) for k in range(len(ok))})

    print("\n=== B. sleeves")
    live = [t for t in challenger.live_like(AS, ctx) if t["t"][:10] < END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:10] < END]
    row("CHAMPION (tilted)", live, kw, cut)
    pools = {"S1": {}, "S2": {}, "S3": {}}; sel = {k: [] for k in pools}
    for s, A in AS.items():
        c = A["c"]
        for i in range(205, len(c) - 5):
            d = A["t"][i][:10]; f = F.get(d)
            if not f or d >= END or not PT.gate_ok(ctx, A["t"][i], "long", "spy200"): continue
            day, five, flw, _ = f
            isf = col[s] in flw
            for nm, hold, stop, base, pick in (("S1", 1, 1e3, day > 0, day > 0 and isf), ("S2", 5, 4.0, day > 0, day > 0 and isf),
                                              ("S3", 5, 4.0, c[i] > A["s200"][i] and c[i] < c[i - 5], five > 0 and isf)):
                # pool: any stock the sleeve could have bought had it not asked for a follower / rising leaders
                if not base: continue
                r = trade(A, i, i + hold, stop)
                if not r: continue
                r.update(sym=s, side="long", rule="leadlag", score=(c[i] / c[i - (5 if nm == "S3" else 1)] - 1) * -100 - 1e6, wk=d)
                pools[nm].setdefault(d, []).append(r)
                if pick and (nm != "S3" or c[i] > A["s200"][i]): sel[nm].append(r)
    for nm, T in sel.items():
        row(nm + " sleeve", T, kw, cut); row("  champion + " + nm, live + T, kw, cut)
        placebo(T, pools[nm], kw, 300)

    print("\n=== C. conditioner of champion dips")
    Fk, T = [], []
    for f, t in zip(flat, live):
        x = F.get(t["t"][:10])
        if not x or col[t["sym"]] not in x[3]: continue
        Fk.append(f); T.append(dict(t, _v=(x[0], x[1], x[3][col[t["sym"]]])))
    early = lambda t: t["t"][:4] <= "2023"; late = lambda t: t["t"][:4] >= "2024"
    row("champion, with feature", T, kw, cut)
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    RULES = {"leaders up on the day": lambda t: t["_v"][0] > 0, "leaders down on the day": lambda t: t["_v"][0] <= 0,
             "leaders up over 5d": lambda t: t["_v"][1] > 0, "leaders down over 5d": lambda t: t["_v"][1] <= 0,
             "stock is in follower half": lambda t: t["_v"][2] < .5, "stock is in leader half": lambda t: t["_v"][2] >= .5}
    E = {}
    for nm, k in RULES.items():
        e = row("early " + nm, [t for t in T if early(t) and k(t)], kw, cut)
        if e["n"] >= 30: E[nm] = e["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and k(t)], kw, cut)
        row("full  " + nm, [t for t in T if k(t)], kw, cut)
    pick = max(E, key=E.get)
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(Fk, T, RULES[pick])
    row("TILT 1.25/0.75 on early pick", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 2 books + 3 sleeves + 6 skip rules + 1 tilt = 12 (run244)")

if __name__ == "__main__":
    main(*sys.argv[1:2])
