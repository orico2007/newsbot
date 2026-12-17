"""Lab run 244 follow-up (POST HOC, chosen after seeing lab_leadlag.py): the champion's dips in stocks in the LEADER half looked
better than in the follower half. Independent check on S&P 500 closes 1990-2015 (close-only champion proxy, lab_oos rules;
survivors) and a per-signal random-subset check on the cache 2021-25.
Usage: python3 lab_leadlag2.py DIR with SP500*.rda"""
import random, sys
import market, research
import lab_oos as O, lab_oos_sp500 as S, lab_leadlag as L

def leader_map(closes):
    """(sym, date) -> leadness rank in [0, 1] on the trailing 60 days (signal day included)."""
    dates, syms, R = L.matrix(closes); out = {}
    for t, ok, s in L.days(R, "levy"):
        rank = s.argsort().argsort() / (len(s) - 1)
        for j, q in zip(ok, rank): out[(syms[j], dates[t])] = float(q)
    return out

def per_signal(name, T, runs=2000):
    """flat PF of leader-half signals against random subsets of the same size."""
    pf = lambda x: research.stat(x)["pf_pct"] or 99
    a = [t for t in T if t["q"] >= .5]; b = [t for t in T if t["q"] < .5]
    rng = random.Random(1)
    beat = sum(pf(a) > pf(rng.sample(T, len(a))) for _ in range(runs)) / runs
    print(f"  {name:12} leader half {O.line(a)} | follower half {O.line(b)} | random subsets beaten {100 * beat:.0f}%")

def main(data):
    k, AS, ctx = O.calibrate()
    import challenger
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] <= "2025"]
    q = leader_map({s: ([d[:10] for d in A["t"]], list(A["c"])) for s, A in AS.items()})
    print("cache, champion signals, flat size, no portfolio limits")
    T = [dict(t, q=q[(t["sym"], t["t"][:10])]) for t in flat if (t["sym"], t["t"][:10]) in q]
    for nm, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("2021-25", "2021", "2025")):
        per_signal(nm, [t for t in T if a <= t["t"][:4] <= b])

    closes, sectors, idates, ic = S.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    P = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    peers = S.peer_scores(P, sectors); q = leader_map(closes)
    sig = [s for s in O.signals(P, O.gate_map(idates, ic), "max2") if s["t"] >= S.START and O.keep(s, O.FULL)]
    sig = [dict(s, score=peers.get((s["sym"], s["t"]), -999), q=q[(s["sym"], s["t"])]) for s in sig if (s["sym"], s["t"]) in q]
    print("\nS&P 500 1990-2015, champion proxy: per signal")
    for n, a, b in S.PERIODS: per_signal(n, O.span(sig, a, b), 500)
    per_signal("all", sig, 500)
    print("portfolio (10% x 12, 4/day):")
    for nm, f in (("all", lambda s: True), ("leader half", lambda s: s["q"] >= .5), ("follower half", lambda s: s["q"] < .5)):
        p = O.taken([s for s in sig if f(s)])
        print(f"  {nm:14} {O.line(p['trades'])} ret {p['ret_pct']} mdd {p['mdd']} | by period {S.period_pf(p['trades'])}")

if __name__ == "__main__":
    main(sys.argv[1])
