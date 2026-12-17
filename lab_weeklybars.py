"""Lab run 240 (2026-12-17): the champion's dip idea on WEEKLY bars, as a second sleeve (own idea; grep of the log for
weekly bar / weekly trend / multi-timeframe found nothing; run 34 bought weekly losers and run 176 used a weekly-sampled
RSI only as a filter of daily dips).
Rules fixed before the first run: weekly bars built from daily (ISO week); decide and fill at the week's last close.
Trend: weekly close > SMA40w and SMA10w > SMA40w. Exit: first week that closes above the prior week's high, else 6 weeks;
stop 2 weekly ATR(14), checked on DAILY bars (gap fills at the open). Six entry variants:
  V1 RSI2w<10   V2 V1 + SPY>200d   V3 V2 + >=10% of stocks with RSI2w<10   V4 V2 + daily vol60>=1.75%
  V5 RSI2w<5 + SPY>200d + breadth + vol60   V6 V2 + weekly IBS<0.25
Pick on 2021-23 PF, confirm 2024-25, 2026 not used for any choice. Same simulator as the champion (10% x 12, 4/day).
Backtest only. Usage: python3 lab_weeklybars.py"""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import SLIP, sma_arr
from lab_52wh import row

STOP, HOLD = 2.0, 6

def weekly(A):
    """Weekly indicator dict from a daily one; "last"[w] is the daily index of the week's final session."""
    ix, key = [], None
    for i, d in enumerate(A["t"]):
        k = datetime.date.fromisoformat(d[:10]).isocalendar()[:2]
        if k != key: ix.append([i, i]); key = k
        else: ix[-1][1] = i
    bars = [{"o": A["o"][a], "h": max(A["h"][a:b + 1]), "l": min(A["l"][a:b + 1]), "c": A["c"][b],
             "v": sum(A["v"][a:b + 1]), "t": A["t"][b]} for a, b in ix]
    W = sweep.build(bars); W["last"] = [b for _, b in ix]
    W["s40"] = sma_arr(W["c"], 40)
    return W

def trend(W, w):
    return W["s40"][w] is not None and W["c"][w] > W["s40"][w] and W["s10"][w] > W["s40"][w]

def trade(A, W, w, stop_k=STOP, hold=HOLD):
    """Buy at week w's close; None if the data ends before the trade can close."""
    atr = W["atr"][w]
    if not atr: return None
    i = W["last"][w]; entry = A["c"][i] * (1 + SLIP / 100); stop = entry - stop_k * atr; n = len(W["c"])
    for k in range(w + 1, min(n, w + hold + 1)):
        for j in range(W["last"][k - 1] + 1, W["last"][k] + 1):
            px = A["o"][j] if A["o"][j] <= stop else stop if A["l"][j] <= stop else None
            if px is not None: return _rec(A, i, j, px, entry, stop_k * atr)
        # the newest week in the cache may be unfinished: it can stop a trade out but not end it at a weekly close
        if k == n - 1 and datetime.date.fromisoformat(A["t"][W["last"][k]][:10]).weekday() < 4: return None
        if W["c"][k] > W["h"][k - 1] or k == w + hold:
            j = W["last"][k]; return _rec(A, i, j, A["c"][j], entry, stop_k * atr)
    return None

def _rec(A, i, j, px, entry, risk):
    pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"t": A["t"][i], "te": A["t"][j], "t_exit": A["t"][j], "pnl_pct": pnl, "R": pnl / (risk / entry * 100), "held": j - i}

def vol60(c, i):
    return statistics.pstdev([c[j] / c[j - 1] - 1 for j in range(i - 59, i + 1)]) * 100 if i >= 60 else 0

def breadth(WS):
    n, a = {}, {}
    for W in WS.values():
        for w, d in enumerate(W["t"]):
            if W["r2"][w] is None: continue
            k = datetime.date.fromisoformat(d[:10]).isocalendar()[:2]
            n[k] = n.get(k, 0) + 1; a[k] = a.get(k, 0) + (W["r2"][w] < 10)
    return {k: a[k] / n[k] for k in n if n[k] > 30}

def candidates(AS, WS, ctx):
    """every trend-passing stock-week with its features and simulated trade."""
    B = breadth(WS); out = []
    for s, A in AS.items():
        W = WS[s]
        for w in range(40, len(W["c"])):
            if W["r2"][w] is None or not trend(W, w): continue
            r = trade(A, W, w)
            if not r: continue
            d = r["t"]; i = W["last"][w]
            # score far below the champion's so that in a shared book the champion's signals get the slots first
            r.update(sym=s, side="long", rule="weekly", score=-W["r2"][w] - 1e6, rsi=W["r2"][w], ibs=W["ibs"][w],
                     spy=PT.gate_ok(ctx, d, "long", "spy200"), vol=vol60(A["c"], i),
                     br=B.get(datetime.date.fromisoformat(d[:10]).isocalendar()[:2], 0))
            out.append(r)
    return out

VARIANTS = [
    ("V1 RSI2w<10", lambda t: t["rsi"] < 10),
    ("V2 + SPY>200d", lambda t: t["rsi"] < 10 and t["spy"]),
    ("V3 + breadth>=10%", lambda t: t["rsi"] < 10 and t["spy"] and t["br"] >= .10),
    ("V4 SPY + vol60>=1.75", lambda t: t["rsi"] < 10 and t["spy"] and t["vol"] >= 1.75),
    ("V5 RSI2w<5 + SPY + breadth + vol", lambda t: t["rsi"] < 5 and t["spy"] and t["br"] >= .10 and t["vol"] >= 1.75),
    ("V6 SPY + weekly IBS<0.25", lambda t: t["rsi"] < 10 and t["spy"] and t["ibs"] < .25),
]

def main():
    from lab_smallacct import simulate, stats
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    live = challenger.live_like(AS, ctx)
    WS = {s: weekly(A) for s, A in AS.items()}
    C = candidates(AS, WS, ctx)
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    print("data through", last, "| stock-weeks in uptrend", len(C), "| first", min(t["t"] for t in C)[:10])
    row("CHAMPION (tilted)", live, kw, cut)
    row("any uptrend week (no dip)", C, kw, cut)
    E, V = {}, {}
    for nm, f in VARIANTS:
        T = V[nm] = [t for t in C if f(t)]
        print(f"\n{nm}: raw signals {len(T)}, avg {statistics.mean(t['pnl_pct'] for t in T):+.2f}%, sessions held {statistics.mean(t['held'] for t in T):.1f}")
        row(nm, T, kw, cut)
        E[nm] = row("  early 21-23", [t for t in T if early(t)], kw, cut)["pf_pct"]
        row("  late 24-25", [t for t in T if late(t)], kw, cut)
        row("  + champion", live + T, kw, cut)
    pick = max(E, key=E.get); S = V[pick]
    print("\nEARLY PICK:", pick, E[pick])

    # placebo: same weeks and counts, stocks drawn at random from those passing the pick's non-dip conditions
    gated = "SPY" in pick or pick.startswith("V3")
    pool, num = {}, {}
    for t in C:
        if (t["spy"] or not gated) and ("vol" not in pick or t["vol"] >= 1.75): pool.setdefault(t["t"], []).append(t)
    for t in S: num[t["t"]] = num.get(t["t"], 0) + 1
    real = lab.portfolio(S, **kw); res = []
    for n in range(500):
        rng = random.Random(n)
        Q = [dict(t, score=rng.random()) for d, k in sorted(num.items()) for t in rng.sample(pool[d], min(k, len(pool[d])))]
        x = lab.portfolio(Q, **kw); res.append((x["pf_pct"], x["ret_pct"]))
    print(f"placebo: PF {real['pf_pct']} beats {sum(real['pf_pct'] > a for a, _ in res)/5:.0f}% (median {sorted(a for a, _ in res)[250]}) | "
          f"return {real['ret_pct']} beats {sum(real['ret_pct'] > b for _, b in res)/5:.0f}% (median {sorted(b for _, b in res)[250]})")

    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    start = min(t["t"] for t in C); days = [d for d in sweep.build(spy)["t"] if d >= start[:10]]
    def mtm(name, T):
        r = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False,
                     size_pct=10, max_pos=12, per_day=4, gross_pct=100); s = stats(r, cut)
        print(f"  {name:32} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in r["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("dollar simulator, daily mark-to-market")
    a = mtm("CHAMPION", live); b = mtm(pick, S); mtm("CHAMPION + pick", live + S)
    print("  monthly corr with champion:", round(statistics.correlation(a, b), 2))
    print("variants tried: 6 entry variants (run240)")

if __name__ == "__main__":
    main()
