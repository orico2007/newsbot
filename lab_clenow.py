"""Lab run 164 (2026-12-07): Clenow "Stocks on the Move" regression momentum as a weekly-rebalanced long sleeve, and combined with
the champion (web idea; sources in data/lab_log.md). PRIMARY (fixed before the first run), on the cached universe (daily bars):
  score = (exp(slope of ln(close) over 90d)^252 - 1) * R^2 of that regression
  eligible = close > SMA100 and no |close-to-close move| > 15% in the last 90 sessions
  every Wednesday (first session on/after Wed): sell holdings that are not eligible or have dropped out of the top 20% by score;
  buy the best-ranked eligible names not held until K=10 holdings, only if SPY > its SMA200 (holdings are kept in a bear regime).
  Entry/exit at that day's close; 0.05% slip per side; equal weight (ATR sizing not modelled); entries 2021-2025, 2026 sealed.
Each holding spell becomes one trade, then goes through the same portfolio simulator (10% x 12, 4/day). Backtest only."""
import math, statistics, datetime
import lab, sweep, challenger
import lab_sscore as SS
import portfolio_test as PT

START, END = "2021-01-01", "2026-01-01"

def reg_score(lc):
    n = len(lc); xm = (n - 1) / 2; ym = sum(lc) / n
    sxx = sum((i - xm) ** 2 for i in range(n)); sxy = sum((i - xm) * (y - ym) for i, y in enumerate(lc))
    b = sxy / sxx; syy = sum((y - ym) ** 2 for y in lc)
    r2 = (sxy * sxy) / (sxx * syy) if syy > 0 else 0
    return (math.exp(b * 252) - 1) * r2

def sleeve(raw, look=90, K=10, keep_pct=0.20, gate=True, every=1, ma=100, gap=0.15, start=START, end=END, slip=sweep.SLIP, rank_only=False):
    spy = raw["SPY"]; sd = [x["t"][:10] for x in spy]; sc = [x["c"] for x in spy]
    s200 = {sd[i]: sc[i] > sum(sc[i - 199:i + 1]) / 200 for i in range(199, len(sd))}
    syms = [s for s in raw if s != "SPY" and s in SS.market.SECTOR_OF and len(raw[s]) >= 300]
    C = {s: {x["t"][:10]: x["c"] for x in raw[s]} for s in syms}
    IX = {s: {x["t"][:10]: i for i, x in enumerate(raw[s])} for s in syms}
    # rebalance days: first session of each ISO week on/after Wednesday
    reb, seen = [], set()
    for d in sd:
        dt = datetime.date.fromisoformat(d); wk = dt.isocalendar()[:2]
        if dt.weekday() >= 2 and wk not in seen: seen.add(wk); reb.append(d)
    reb = reb[::every]
    hold, out = {}, []  # sym -> entry date
    k = slip / 100
    for d in reb:
        if d < start and not hold: continue
        sc_ = {}
        for s in syms:
            i = IX[s].get(d)
            if i is None or i < max(look, ma, 90): continue
            cc = [x["c"] for x in raw[s][i - max(look, 90):i + 1]]
            ok = cc[-1] > sum(cc[-ma:]) / ma and all(abs(cc[j] / cc[j - 1] - 1) <= gap for j in range(len(cc) - 90, len(cc)))
            sc_[s] = (reg_score([math.log(x) for x in cc[-look:]]), ok)
        ranked = sorted((s for s in sc_ if sc_[s][1]), key=lambda s: -sc_[s][0])
        top = set(ranked[:max(K, int(len(sc_) * keep_pct))]) if not rank_only else set(ranked[:K])
        for s in list(hold):
            if s not in top or s not in sc_ or d >= end and False:
                if s in C and d in C[s]:
                    e = hold.pop(s); pnl = (C[s][d] * (1 - k) / (C[s][e] * (1 + k)) - 1) * 100
                    out.append(dict(sym=s, t=e, t_exit=d, held=IX[s][d] - IX[s][e], pnl_pct=pnl, R=pnl, score=0.0))
        if start <= d < end and (s200.get(d) or not gate):
            for s in ranked:
                if len(hold) >= K: break
                if s not in hold: hold[s] = d
    last = sd[-1]
    for s, e in hold.items():  # close open spells at the last bar
        if last in C[s]:
            pnl = (C[s][last] * (1 - k) / (C[s][e] * (1 + k)) - 1) * 100
            out.append(dict(sym=s, t=e, t_exit=last, held=IX[s][last] - IX[s][e], pnl_pct=pnl, R=pnl, score=0.0))
    return out

def stats_spells(T, nm):
    tt = [t for t in T if START <= t["t"] < END]
    w = [t["pnl_pct"] for t in tt]
    g = sum(x for x in w if x > 0); l = -sum(x for x in w if x < 0)
    yrs = " ".join(f"{y}:{round(sum(x for x in [t['pnl_pct'] for t in tt if t['t'][:4]==y] if x>0)/max(1e-9,-sum(x for x in [t['pnl_pct'] for t in tt if t['t'][:4]==y] if x<0)),2)}" for y in SS.YEARS)
    print(f"  [own book, K slots] {nm}: spells={len(tt)} win={round(100*sum(x>0 for x in w)/max(1,len(w)),1)} PF={round(g/max(l,1e-9),2)} avg={round(statistics.mean(w),2) if w else 0} held={round(statistics.mean(t['held'] for t in tt),1) if tt else 0} | {yrs}")

if __name__ == "__main__":
    raw = lab.load_bars(); V = 0
    def r(nm, T):
        global V; V += 1
        stats_spells(T, nm)
        return SS.row(nm, T)
    T0 = sleeve(raw)
    P = r("PRIMARY 90d, K10, keep top20%, weekly, gate", T0)
    r("lookback 60d", sleeve(raw, look=60))
    r("lookback 125d", sleeve(raw, look=125))
    r("strict: keep only top K", sleeve(raw, rank_only=True))
    r("biweekly rebalance", sleeve(raw, every=2))
    r("no SPY gate", sleeve(raw, gate=False))
    r("K=5", sleeve(raw, K=5))
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = SS.row("champion (tilted) reference", champ)
    comb = [dict(t, score=t["score"] + 1000) for t in champ]
    V += 1; SS.row("champion + Clenow sleeve (champion first)", comb + [t for t in T0 if START <= t["t"] < END])
    cm = SS.monthly(C["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = SS.monthly(SS.take([t for t in T0 if START <= t["t"] < END])["trades"])
    print("monthly corr champion vs sleeve:", round(statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]), 2))
    spy = raw["SPY"]; sc = {x["t"][:10]: x["c"] for x in spy}
    ys = sorted(d for d in sc if START <= d < END)
    print("SPY buy&hold 2021-2025 %:", round((sc[ys[-1]] / sc[ys[0]] - 1) * 100, 1))
    print("variants this run:", V)
