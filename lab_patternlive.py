"""Daily round 2026-12-13: are the live chart-pattern swing losses normal for the lab-run-109 pattern book, and how does that book do by regime? Diagnostic only."""
import sys, json, csv, pickle, datetime, random, multiprocessing as mp
sys.path.insert(0, ".")
import lab, market, lab_patternbook as P
from rules_loader import load_rules
bars = lab.load_bars(); rules = load_rules(); universe = [s for s in rules["swing"]["watchlist"] if len(bars.get(s, [])) >= 300]
bt = json.load(open("data/backtest.json")); sc = json.load(open("data/scorecard.json"))
disabled = sorted(set(bt.get("disabled", [])) | set(sc.get("disabled", []))); off = set(bt.get("disabled_sides", []))
cache = lab.CACHE / "patternbook_recs.pkl"
if cache.exists(): recs = pickle.load(open(cache, "rb"))
else:
    recs = []
    with mp.Pool(2) as pool:
        for r in pool.imap_unordered(P.collect, [(s, bars[s], disabled, off) for s in universe]): recs += r
    recs.sort(key=lambda r: (r["t"], r["sym"], r["p"])); pickle.dump(recs, open(cache, "wb"))
days = [b["t"][:10] for b in bars["SPY"] if b["t"][:10] >= "2021-01-01"]
states = P.market_state(bars, days)
book = P.joint([], P.build(recs, bars, states, True), days)[0]
book.sort(key=lambda t: (t["t_exit"], t["sym"]))
NOT = {"news", "mr_A", "mr_E", "mr_F", "cum_rsi2"}
rows = list(csv.DictReader(open("data/trades.csv")))
live = [float(r["pnl_pct"]) for r in rows if r["strategy"] == "swing" and r["pattern"] not in NOT]
def st(x):
    g = sum(v for v in x if v > 0); l = -sum(v for v in x if v <= 0)
    return len(x), round(100 * sum(v > 0 for v in x) / len(x), 1), round(g / l, 2) if l else None, round(sum(x) / len(x), 2)
n = len(live); print("data through", days[-1], "| live chart-pattern swing (n, win%, PF, avg%):", st(live))
print("backtest book, all:", st([t["pnl_pct"] for t in book]))
W = [st([t["pnl_pct"] for t in book[i:i + n]]) for i in range(len(book) - n + 1)]
lp, lw, lpf, la = st(live)
print(f"rolling {n}-trade windows: {len(W)} | PF<=live {100*sum(w[2] is not None and w[2] <= lpf for w in W)/len(W):.1f}% | avg<=live {100*sum(w[3] <= la for w in W)/len(W):.1f}% | win<=live {100*sum(w[1] <= lw for w in W)/len(W):.1f}%")
print("worst window avg%:", min(w[3] for w in W), "| worst PF:", min(w[2] for w in W if w[2] is not None))
for reg in ("bull", "neutral", "bear"):
    x = [t for t in book if states[t["t"]][0] == reg]
    print(reg, st([t["pnl_pct"] for t in x]), "by year:", {y: st([t["pnl_pct"] for t in x if t["t"][:4] == y])[2] for y in ("2021","2022","2023","2024","2025","2026") if any(t["t"][:4]==y for t in x)})
