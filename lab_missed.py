"""Lab run 110 (2026-12-01): what does a MISSED stock session cost the mean-reversion champion, and should the bot
catch up on the missed signals at the next close? Follow-up of the unstarted 2026-11-30 session. Years 2021-25 only (2026 sealed).
Model of a missed day: no entries and no software exits (close>prior high, time stop); the broker stop still works. Backtest only."""
import random
import lab, sweep, challenger
import portfolio_test as PT
import lab_breadth, lab_sector, lab_filteraudit as FA
from sweep import SLIP

def sim_missed(A, i, miss=frozenset(), k=4.0, hold=7):
    """long, filled at the close of bar i; dates in `miss` cannot run the software exits."""
    c, h, l, o, t = A["c"], A["h"], A["l"], A["o"], A["t"]; n = len(c); atr = A["atr"][i]
    if not atr or min(n - 1, i + hold) <= i: return None
    entry = c[i] * (1 + SLIP / 100); stop = entry - k * atr; px, jx = None, n - 1
    for j in range(i + 1, n):
        if o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if t[j][:10] not in miss and (c[j] > h[j - 1] or j >= i + hold): px, jx = c[j], j; break
    if px is None: px = c[jx]
    pnl = (px * (1 - SLIP / 100) / entry - 1) * 100
    return {"t": t[i], "te": t[jx], "t_exit": t[jx], "pnl_pct": pnl, "R": pnl / (k * atr / entry * 100), "held": jx - i}

def delayed(AS, sigs, d, only_below=False):
    """the same signals filled d sessions later (optionally only if that close is still <= the signal close)."""
    out = []
    for s in sigs:
        A = AS[s["sym"]]; i = s["i"] + d
        if i >= len(A["c"]) or A["t"][i][:4] > s["d"][:4] == "2025" or (only_below and A["c"][i] > A["c"][s["i"]]): continue
        r = sim_missed(A, i)
        if r: out.append(dict(r, sym=s["sym"], side="long", score=s["score"]))
    return out

def with_outage(AS, sigs, miss, catch_up):
    """trade list when the dates in `miss` are skipped; catch_up: a missed signal is filled at the next close if that day runs."""
    out = []
    for s in sigs:
        A = AS[s["sym"]]; i = s["i"]
        if A["t"][i][:10] in miss:
            i += 1
            if not catch_up or i >= len(A["c"]) or A["t"][i][:10] in miss or A["t"][i][:4] > s["d"][:4] == "2025": continue
        r = sim_missed(A, i, miss)
        if r: out.append(dict(r, sym=s["sym"], side="long", score=s["score"]))
    return out

def signals(AS, ctx):
    B, F = lab_breadth.breadth_series(AS), lab_sector.feats(AS)
    raw = FA.raw_signals(AS, ctx, B, F)
    return [s for s in raw if FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"])]

def line(name, T):
    P = FA.port(T)
    ys = {}
    for y in sorted({t["t"][:4] for t in P["trades"]}):
        ys[y] = lab.research.stat([t for t in P["trades"] if t["t"][:4] == y])["pf_pct"]
    print(f"{name:46} n={P['n']:4} win={P['win']:5} PF={P['pf_pct']:5} avg={P['avg_pct']:5} ret={P['ret_pct']:5} mdd={P['mdd']:4} | {ys}")

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    S = [s for s in signals(AS, ctx) if "2021" <= s["d"][:4] <= "2025"]
    periods = [("2021-25", "2021", "2025"), ("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")]
    print("A. the same signals filled late (flat size)")
    for lbl, a, b in periods:
        P = [s for s in S if a <= s["d"][:4] <= b]; print(lbl)
        for nm, d, ob in (("on time (close of signal day)", 0, False), ("1 session late", 1, False),
                          ("1 late, only if close <= signal close", 1, True), ("2 sessions late", 2, False)):
            line("  " + nm, delayed(AS, P, d, ob))
    print("\nB. random missed sessions, 500 draws, 2021-25 (median [p10, p90])")
    days = sorted({d[:10] for d in AS["AAPL"]["t"] if "2021" <= d[:4] <= "2025"})
    base = FA.port(with_outage(AS, S, frozenset(), False))
    print("no outage: ret", base["ret_pct"], "PF", base["pf_pct"], "mdd", base["mdd"])
    for rate in (0.02, 0.05, 0.20):
        rng = random.Random(5); res = {False: [], True: []}
        for _ in range(500):
            miss = frozenset(rng.sample(days, round(rate * len(days))))
            for cu in res: res[cu].append(FA.port(with_outage(AS, S, miss, cu)))
        for cu, R in res.items():
            q = lambda key: [sorted(p[key] for p in R)[int(x * (len(R) - 1))] for x in (.5, .1, .9)]
            print(f"miss {rate:4.0%} catch-up={cu!s:5} ret {q('ret_pct')} PF {q('pf_pct')} mdd {q('mdd')}")
        diff = sorted(a["ret_pct"] - b["ret_pct"] for a, b in zip(res[True], res[False]))
        print(f"   catch-up minus skip, return: median {diff[250]:.1f} [p10 {diff[50]:.1f}, p90 {diff[450]:.1f}]")
