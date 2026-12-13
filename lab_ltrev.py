"""Lab run 209: LONG-TERM REVERSAL (De Bondt & Thaler) as a conditioner of the champion's dips: do dips in multi-year losers
bounce better than dips in multi-year winners? Web idea. Audit, backtest only.
Sources: https://alphaarchitect.com/short-term-momentum-and-long-term-reversals-can-coexist/ ,
https://alphaarchitect.com/2023/04/combining-reversals/ (claims not trusted).
Data and close-only proxy of runs 201/208 (lab_oos_sp500.py): 498 S&P 500 names, 1990-2015. Run: python3 lab_ltrev.py DATA
BIAS, stated before the first result: members as of end-2015, so a past loser in this list is one that recovered enough to stay.
That flatters losers. A "losers are better" result here is therefore weak; "losers are not better" is strong."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, lab, challenger, research
import lab_oos as O
import lab_oos_sp500 as L

# fixed before the first backtest. Formation window ends 252 sessions (1 year) before the signal.
LOOKBACKS = (("3y (t-48m..t-12m)", 1008), ("5y (t-60m..t-12m)", 1260))
SKIP = 252
LOSER, WINNER = 1 / 3, 2 / 3

def past_return(c, i, back, skip=SKIP):
    """return from i-back to i-skip; None without enough history. Never looks past i-skip."""
    return c[i - skip] / c[i - back] - 1 if i >= back else None

def ranks(AS, dates, back):
    """(sym, date) -> percentile (0 = biggest long-term loser) among every stock with history that day; needs 50+ stocks."""
    day = {d: [] for d in dates}
    for s, A in AS.items():
        for i, d in enumerate(A["t"]):
            if d in day:
                r = past_return(A["c"], i, back)
                if r is not None: day[d].append((r, s))
    out = {}
    for d, v in day.items():
        if len(v) < 50: continue
        v.sort()
        for k, (_, s) in enumerate(v): out[(s, d)] = k / (len(v) - 1)
    return out

def tilt(T, key="p"):
    """1.25x losers, 0.75x winners; PF and return are then size-weighted."""
    out = []
    for t in T:
        m = 1.25 if t[key] < LOSER else 0.75 if t[key] >= WINNER else 1.0
        out.append(dict(t, pnl_pct=t["pnl_pct"] * m, R=t["R"] * m))
    return out

def variants(S):
    """name -> portfolio result for signals S (all carry the percentile 'p')."""
    ref = O.taken(S)
    return [("REF (FULL, live order)", ref),
            ("V1 skip winners", O.taken([s for s in S if s["p"] < WINNER])),
            ("V2 losers only", O.taken([s for s in S if s["p"] < LOSER])),
            ("V3 size tilt 1.25/0.75", O.taken(tilt(S))),
            ("V4 rank losers first", O.taken([dict(s, score=1 - s["p"]) for s in S]))]

def terciles(S):
    return [("loser", [s for s in S if s["p"] < LOSER]), ("middle", [s for s in S if LOSER <= s["p"] < WINNER]),
            ("winner", [s for s in S if s["p"] >= WINNER])]

def avg(T): return sum(t["pnl_pct"] for t in T) / len(T) if T else float("nan")

def report(raw, rk, label):
    for set_name, f in (("FULL champion filters", O.FULL), ("base: uptrend + SPY>200d", O.VARIANTS[0][1])):
        S = [dict(s, p=rk[(s["sym"], s["t"])]) for s in raw if (s["sym"], s["t"]) in rk and O.keep(s, f)]
        U = [s for s in S if L.unseen(s)]
        print(f"\n  [{label}] {set_name}: signals by past-return tercile, unseen years, no portfolio limits")
        for n, T in terciles(U): print(f"    {n:7} {O.line(T)}")
        groups = dict(terciles(S))
        wins = 0; cells = []
        for pn, a, b in L.PERIODS:
            lo, hi = O.span(groups["loser"], a, b), O.span(groups["winner"], a, b)
            cells.append(f"{pn} {research.stat(lo)['pf_pct']}/{len(lo)} vs {research.stat(hi)['pf_pct']}/{len(hi)} (avg {avg(lo):.2f}/{avg(hi):.2f})")
            if pn in L.UNSEEN: wins += avg(lo) > avg(hi)
        print(f"    loser vs winner PF/n by period: " + "; ".join(cells))
        ys = sorted({s["t"][:4] for s in groups["loser"]} & {s["t"][:4] for s in groups["winner"]})
        by = sum(avg(O.span(groups["loser"], y, y)) > avg(O.span(groups["winner"], y, y)) for y in ys)
        print(f"    loser avg > winner avg in {wins}/{len(L.UNSEEN)} unseen periods, {by}/{len(ys)} years")
        if f is O.FULL:
            print(f"    {'portfolio':24} | unseen pooled | ret% / maxDD% | PF/n by period | PF/n last 3 years 2013-15")
            for name, P in variants(S):
                T = P["trades"]
                print(f"    {name:24} {O.line([t for t in T if L.unseen(t)])} | {P['ret_pct']:7} / {P['mdd']:4} | {L.period_pf(T)} | {O.line(O.span(T, '2013', '2015'))}")

def main(data):
    k, _, _ = O.calibrate()
    closes, sectors, idates, ic = L.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)          # this process only: GICS sectors for the cap
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic)
    modes = {m: [s for s in O.signals(AS, gate, m) if s["t"] >= L.START] for m in ("max2", "half_atr", "sma5")}
    dates = {s["t"] for raw in modes.values() for s in raw}
    print(f"{len(AS)} stocks; 8 portfolio variants (4 rules x 2 lookbacks)")
    for label, back in LOOKBACKS:
        rk = ranks(AS, dates, back)
        for m, raw in modes.items():
            print(f"\n=== past return {label}, exit proxy {m}")
            report(raw, rk, m)

if __name__ == "__main__":
    main(sys.argv[1])
