"""Lab run 212: should the champion sometimes WAIT before taking the live exit? (own idea; no web source). Backtest only.
Earlier exit work changed the exit level or added targets/trails (runs 25, 28, 42, 124, 129); none deferred the live signal.
Rules fixed before the first run. Stop (4 ATR) and the 7-session time limit are unchanged in all of them.
  W1/W2  minimum hold: ignore the exit signal before session 2 / 3
  W3/W4  the first exit signal closes strong (IBS >= 0.8) / weak (IBS < 0.5): hold one more session, sell at that close
  W5     the first exit signal comes on a day SPY closed down: hold one more session
  W6     exit needs a close above the highest high of the previous TWO sessions
  C1     control for W3-W5: hold one more session after EVERY first signal
Entries 2021-2025 (2026 sealed). 2021-23 picks, 2024-25 confirms. Same entries and size tilt in every row.
    python3 lab_exitwait.py          the table on the price cache
    python3 lab_exitwait.py DATA     second look: marked-to-market drawdown, and run 208's 1990-2015 sample (close-only, so the
                                     IBS rules cannot be tested there; DATA = folder with SP500*.rda, see lab_oos_sp500.py)"""
import collections, random
import sweep, challenger, research, lab
import portfolio_test as PT
from sweep import SLIP
from lab_breadth import breadth_series
from lab_sector import feats
import lab_filteraudit as FA

def ibs(A, j):
    rng = A["h"][j] - A["l"][j]
    return (A["c"][j] - A["l"][j]) / rng if rng > 0 else 0.5

def sim(A, i, min_hold=1, defer=None, look=1, stop_k=4.0, hold=7):
    """One long trade bought at the close of bar i. defer(A, j) -> True: the first exit signal (bar j) is not taken and the
    trade is sold at the close of j+1 (stop checked first, time limit still binds). look: the close must beat the highest
    high of the previous `look` sessions."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; n = len(c); atr = A["atr"][i]
    if not atr: return None
    entry = c[i] * (1 + SLIP / 100); stop = entry - stop_k * atr
    last = min(n - 1, i + hold)
    if last <= i: return None
    px, jx, waiting, deferred = None, last, False, False
    for j in range(i + 1, last + 1):
        if o[j] <= stop: px, jx = o[j], j; break
        if l[j] <= stop: px, jx = stop, j; break
        if waiting: px, jx = c[j], j; break
        if j - i >= min_hold and c[j] > max(h[max(0, j - look):j]):
            if defer and j < last and defer(A, j): waiting = deferred = True; continue
            px, jx = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "te": A["t"][jx], "jx": jx, "pnl_pct": pnl, "R": pnl / (stop_k * atr / entry * 100),
            "held": jx - i, "deferred": deferred}

def variants(spy_down):
    return [("E0 live exit", {}),
            ("W1 minimum hold 2", dict(min_hold=2)),
            ("W2 minimum hold 3", dict(min_hold=3)),
            ("W3 wait if exit day IBS>=0.8", dict(defer=lambda A, j: ibs(A, j) >= 0.8)),
            ("W4 wait if exit day IBS<0.5", dict(defer=lambda A, j: ibs(A, j) < 0.5)),
            ("W5 wait if SPY down that day", dict(defer=lambda A, j: A["t"][j][:10] in spy_down)),
            ("W6 close > high of prior 2 days", dict(look=2)),
            ("C1 control: always wait one day", dict(defer=lambda A, j: True))]

def boot_ci(diff_by_day, n=2000, seed=5):
    """(mean, 5th, 95th percentile) of a per-trade difference, resampling entry days."""
    D = list(diff_by_day.values()); rng = random.Random(seed); b = []
    for _ in range(n):
        x = [v for d in rng.choices(D, k=len(D)) for v in d]; b.append(sum(x) / len(x))
    b.sort(); x = [v for d in D for v in d]
    return sum(x) / len(x), b[n // 20], b[n * 19 // 20 - 1]

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    spy = lab.load_bars()["SPY"]
    spy_down = {spy[k]["t"][:10] for k in range(1, len(spy)) if spy[k]["c"] < spy[k - 1]["c"]}
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    S = [s for s in raw if FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"]) and "2021" <= s["d"][:4] <= "2025"]
    flags = FA.flags_by_day(); M = {s["d"]: FA.mult(flags(s["d"])) for s in S}
    V = variants(spy_down)
    print("data through", spy[-1]["t"][:10], "signals", len(S), "| variants tried:", len(V) - 2, "+ 1 control")
    flat = {}
    for name, kw in V:
        flat[name] = [dict(r, sym=s["sym"], t_exit=r["te"], side="long", score=s["score"])
                      for s in S for r in [sim(AS[s["sym"]], s["i"], **kw)] if r]
    print("| variant | n | win | PF | avg% | ret% | mdd% | PF 21-23 / 24-25 | 2025 n/PF | PF by year 21..25 | ret by period 21-23 / 24-25 | held | waited |")
    for name, _ in V:
        P = lab.portfolio(FA.sized(flat[name], M), **challenger.DEF_PORT); tt = P["trades"]
        st = lambda a, b: research.stat([t for t in tt if a <= t["t"][:4] <= b])
        ys = "/".join(str(st(str(y), str(y))["pf_pct"]) for y in range(2021, 2026))
        sub = [lab.portfolio(FA.sized([t for t in flat[name] if a <= t["t"][:4] <= b], M), **challenger.DEF_PORT)["ret_pct"]
               for a, b in (("2021", "2023"), ("2024", "2025"))]
        print(f"| {name} | {P['n']} | {P['win']} | {P['pf_pct']} | {P['avg_pct']} | {P['ret_pct']} | {P['mdd']} | "
              f"{st('2021','2023')['pf_pct']} / {st('2024','2025')['pf_pct']} | {st('2025','2025')['n']}/{st('2025','2025')['pf_pct']} | {ys} | "
              f"{sub[0]} / {sub[1]} | {sum(t['held'] for t in tt)/len(tt):.2f} | {sum(t['deferred'] for t in flat[name])} |")
    print("\npaired per-signal difference vs live exit (all signals, flat, % per trade), 90% bootstrap over entry days")
    base = {(t["sym"], t["t"]): t["pnl_pct"] for t in flat[V[0][0]]}
    for name, _ in V[1:]:
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("all", "2021", "2025")):
            days, changed = collections.defaultdict(list), 0
            for t in flat[name]:
                k = (t["sym"], t["t"])
                if k in base and a <= t["t"][:4] <= b:
                    days[t["t"]].append(t["pnl_pct"] - base[k]); changed += abs(t["pnl_pct"] - base[k]) > 1e-9
            m, lo, hi = boot_ci(days)
            print(f"  {name:34} {lbl:8} n={sum(map(len, days.values()))} changed={changed} mean={m:+.3f} [{lo:+.3f}, {hi:+.3f}]")

# ---------------------------------------------------------------- second look: marked-to-market drawdown, and 1990-2015
def sim_close(A, i, mode, min_hold=1, wait=None):
    """lab_oos.sim (close-only proxy, stop on the close) with a minimum hold, or a one-session wait after the first exit signal."""
    import lab_oos as O
    c = A["c"]; last = min(len(c) - 1, i + O.HOLD)
    if last <= i: return None
    entry = c[i] * (1 + O.SLIP / 100); stop = entry - O.STOP * A["atr"][i]; j, waiting = i, False
    for j in range(i + 1, last + 1):
        if c[j] <= stop or waiting: break
        if j - i >= min_hold and O.exit_hit(A, j, mode):
            if wait and j < last and wait(A, j): waiting = True; continue
            break
    pnl = (c[j] * (1 - O.SLIP / 100) / entry - 1) * 100
    return {"t": A["t"][i], "te": A["t"][j], "t_exit": A["t"][j], "pnl_pct": pnl, "R": pnl / (O.STOP * A["atr"][i] / entry * 100)}

def mtm_cache(sizes=((10, "E0"), (10, "W1"), (10, "W2"), (10, "C1"), (15, "E0"))):
    """the same rows with drawdown marked to market daily (lab run 210's simulator); 15% size is the 'just bet more' rival."""
    import challenger, lab_sizestress as SS
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    S = [s for s in raw if FA.passes(FA.LIVE, s["s5200"], s["gate"], s["breadth"], s["vol"], s["z"]) and "2021" <= s["d"][:4] <= "2025"]
    flags = FA.flags_by_day(); price = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    cal = [d for d in AS["AAPL"]["t"] if min(s["d"] for s in S) <= d[:10] and d[:4] <= "2025"]
    kws = {n.split()[0]: kw for n, kw in variants(set())}
    print("\nprice cache 2021-25, drawdown marked to market\n" + SS.HEAD)
    for size, key in sizes:
        T = []
        for s in S:
            r = sim(AS[s["sym"]], s["i"], **kws[key])
            if r: T.append(dict(r, sym=s["sym"], t_exit=r["te"], score=s["score"], px=price[s["sym"]][r["t"]], m=FA.mult(flags(s["d"]))))
        SS.row(f"{key} size {size}%", SS.stats(SS.simulate(T, price, cal, size)))

def long_part(data):
    import market, lab_oos as O, lab_oos_sp500 as L, lab_sizestress as SS
    k, _, _ = O.calibrate()
    closes, sectors, idates, ic = L.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic); peers = L.peer_scores(AS, sectors)
    down = {idates[n] for n in range(1, len(ic)) if ic[n] < ic[n - 1]}
    price = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    cal = [d for d in idates if d >= L.START]
    V = [("E0 exit proxy as is", {}), ("W1 minimum hold 2", dict(min_hold=2)), ("W2 minimum hold 3", dict(min_hold=3)),
         ("W5 wait if index down that day", dict(wait=lambda A, j: A["t"][j] in down)),
         ("C1 control: always wait one day", dict(wait=lambda A, j: True))]
    for mode in ("max2", "half_atr", "sma5"):
        S = [dict(s, score=peers.get((s["sym"], s["t"]), -999)) for s in O.signals(AS, gate, mode)
             if s["t"] >= L.START and O.keep(s, O.FULL)]
        index = {s: {d: n for n, d in enumerate(A["t"])} for s, A in AS.items()}
        print(f"\n1990-2015, exit proxy {mode}: {len(S)} full-filter signals\n{SS.HEAD}   15% size row = 'just bet more'")
        base = {}
        for name, kw in V + [("E0 at 15% size", None)]:
            size = 15 if kw is None else 10
            T = []
            for s in S:
                r = sim_close(AS[s["sym"]], index[s["sym"]][s["t"]], mode, **(kw or {}))
                T.append(dict(r, sym=s["sym"], score=s["score"], px=price[s["sym"]][s["t"]]))
            R = SS.simulate(T, price, cal, size); SS.row(name, SS.stats(R))
            per = " ".join(f"{a}:{SS.pf([t for t in R['taken'] if lo <= t['t'][:4] <= hi])}" for a, lo, hi in L.PERIODS)
            print(f"      PF by period {per}")
            if kw == {}: base = {(t["sym"], t["t"]): t["pnl_pct"] for t in T}
            elif kw:
                for lbl, a, b in (("1990-2002", "1990", "2002"), ("2003-2015", "2003", "2015")):
                    days = collections.defaultdict(list)
                    for t in T:
                        if a <= t["t"][:4] <= b: days[t["t"]].append(t["pnl_pct"] - base[(t["sym"], t["t"])])
                    m, lo, hi = boot_ci(days)
                    print(f"      paired vs E0 {lbl}: mean={m:+.3f} [{lo:+.3f}, {hi:+.3f}]")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1: mtm_cache(); long_part(sys.argv[1])
    else: main()
