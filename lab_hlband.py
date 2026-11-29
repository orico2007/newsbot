"""Lab run 94 (2026-11-29): 'range band' pullback (10d high minus 2.5 x 25d average range, plus IBS<0.3) on single stocks. Web idea. Backtest only.
Sources (fetched; published on QQQ/SPY only, unverified): https://www.quantitativo.com/p/a-mean-reversion-strategy-with-211 ,
https://github.com/idousse/mean-reversion-strategy
Rules: band = max(high, 10) - mult x mean(high - low, 25); long at the close if close < band and IBS < 0.3; exit on close > prior day's high."""
import datetime
import numpy as np
import lab, sweep, challenger, research
from sweep import SLIP, gate_ok
from lab_sector import feats
from lab_partialbar import setup, run_once, metrics

START = 300          # the 300-day SMA filter needs 300 bars; every variant starts here so they are comparable
HI_N, RNG_N, IBS_MAX = 10, 25, 0.3

def sma(c, i, n):
    return sum(c[i - n + 1:i + 1]) / n

def band_signal(A, i, mult=2.5):
    h, l, c = A["h"], A["l"], A["c"]
    if i < max(HI_N, RNG_N) - 1 or h[i] <= l[i]: return False
    band = max(h[i - HI_N + 1:i + 1]) - mult * sum(h[k] - l[k] for k in range(i - RNG_N + 1, i + 1)) / RNG_N
    return c[i] < band and (c[i] - l[i]) / (h[i] - l[i]) < IBS_MAX

def sim_band(A, i, stop_k=None, hold=30, sma_exit=0):
    """long at close[i]; exit close > prior high, or close < SMA(sma_exit), or intraday stop_k x ATR stop, or after `hold` bars."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; n = len(c)
    last = min(n - 1, i + hold)
    if last <= i: return None
    entry = c[i] * (1 + SLIP / 100); atr = A["atr"][i]; stop = entry - stop_k * atr if stop_k else None
    px, jx = None, last
    for j in range(i + 1, last + 1):
        if stop is not None and o[j] <= stop: px, jx = o[j], j; break
        if stop is not None and l[j] <= stop: px, jx = stop, j; break
        if c[j] > h[j - 1] or (sma_exit and c[j] < sma(c, j, sma_exit)): px, jx = c[j], j; break
    if px is None: px = c[last]
    pnl = (px * (1 - SLIP / 100) / entry - 1) * 100
    return {"t": A["t"][i], "te": A["t"][jx], "t_exit": A["t"][jx], "pnl_pct": pnl, "held": jx - i,
            "R": pnl / ((stop_k or 4.0) * atr / entry * 100), "mae": (min(l[i + 1:jx + 1]) / entry - 1) * 100}

def sleeve(AS, ctx, F, B, mult=2.5, above=0, spy=False, vol=None, breadth=False, cool=3, **ex):
    out = []
    for s, A in AS.items():
        c = A["c"]; cd = 0
        for i in range(START, len(c) - 2):
            if i < cd or not A["atr"][i] or not band_signal(A, i, mult): continue
            d = A["t"][i]
            if above and c[i] <= sma(c, i, above): continue
            if spy and not gate_ok(ctx, d, "long", "spy200"): continue
            if vol is not None:
                v = challenger.vol60(A, i)
                if v is None or v < vol: continue
            if breadth and B.get(d[:10], 0) < .10: continue
            cd = i + cool
            r = sim_band(A, i, **ex)
            if r:
                f = F.get((s, d)); r.update(sym=s, side="long", rule="band", score=-f["m3"] if f else 50); out.append(r)
    return out

def breadth_rsi2(AS):
    cnt, low = {}, {}
    for A in AS.values():
        for i in range(6, len(A["c"])):
            x = A["r2"][i]
            if x is None: continue
            d = A["t"][i][:10]; cnt[d] = cnt.get(d, 0) + 1; low[d] = low.get(d, 0) + (x < 10)
    return {d: low[d] / n for d, n in cnt.items() if n > 30}

YEARS = "2021 2022 2023 2024 2025 2026".split()

def show(name, T, cut):
    m = metrics(T, cut); tt = m["taken"]
    def per(a, b): return research.stat([t for t in tt if a <= t["t"][:4] <= b])["pf_pct"]
    n12 = sum(t["t"] >= cut for t in tt)
    print(f"| {name} | {m['n']} | {m['win']} | {m['pf']} | {m['ret']} | {m['mdd']} | {n12} / {m['l12']} | "
          + "/".join(str(m["years"].get(y, "-")) for y in YEARS) + f" | {per('2021','2023')} | {per('2024','2025')} |", flush=True)
    return m

if __name__ == "__main__":
    AS, ctx, PS, dates = setup(); F = feats(AS); B = breadth_rsi2(AS)
    last = dates[-1]; cut = (datetime.date.fromisoformat(last[:10]) - datetime.timedelta(days=365)).isoformat()
    live = run_once(AS, PS, ctx["a200"], F, dates, 0, 0, np.random.default_rng(0))
    print("data through", last)
    print("| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n/PF | PF 2021/22/23/24/25/26 | PF 21-23 | PF 24-25 |\n|---|---|---|---|---|---|---|---|---|---|")
    LM = show("LIVE ref (vol60+zreg)", live, cut)
    house = dict(above=300, spy=True, stop_k=4.0, hold=7)
    V = [("V1 published base: no filter, no stop (30d cap)", {}),
         ("V2 regime: entry only close>SMA300", dict(above=300)),
         ("V3 dynamic stop: V2 + exit close<SMA300", dict(above=300, sma_exit=300)),
         ("V4 V2 + SPY>200d, stop 4ATR, hold 7", house),
         ("V5 V4 + vol60>=1.75", dict(house, vol=1.75)),
         ("V6 V5 + breadth>=10%", dict(house, vol=1.75, breadth=True)),
         ("V7 V6 band mult 2.0", dict(house, vol=1.75, breadth=True, mult=2.0)),
         ("V8 V6 band mult 3.0", dict(house, vol=1.75, breadth=True, mult=3.0))]
    sl = {}
    for nm, kw in V:
        sl[nm] = T = sleeve(AS, ctx, F, B, **kw); m = show(nm, T, cut)
        print(f"    avg hold {np.mean([t['held'] for t in m['taken']]):.1f}d, avg% {np.mean([t['pnl_pct'] for t in m['taken']]):.2f}, worst trade {min(t['pnl_pct'] for t in m['taken']):.1f}%, worst MAE {min(t['mae'] for t in m['taken']):.1f}%")
    print("-- combined with LIVE (live trades first on ties; same symbol-day deduplicated)")
    lk = {(t["sym"], t["t"]) for t in live}
    for nm in [v[0] for v in V[3:]]:
        extra = [dict(t) for t in sl[nm] if (t["sym"], t["t"]) not in lk]
        show("LIVE + " + nm[:2], live + extra, cut)
        print(f"    overlap: {100 * sum((t['sym'], t['t']) in lk for t in sl[nm]) / len(sl[nm]):.0f}% of sleeve signals are LIVE signals; non-overlap alone:")
        show("    non-LIVE part of " + nm[:2], extra, cut)
    print("-- as conditioner of LIVE")
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    for mult in (2.0, 2.5):
        on = [t for t in live if band_signal(AS[t["sym"]], IX[t["sym"]][t["t"]], mult)]
        k = {(t["sym"], t["t"]) for t in on}
        show(f"LIVE and band {mult}", on, cut); show(f"LIVE and NOT band {mult}", [t for t in live if (t["sym"], t["t"]) not in k], cut)
    print("variants tried: 8 sleeves + 5 combinations + 2 conditioners (x on/off)")
