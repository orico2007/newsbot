"""Lab run 168 (2026-12-08): McClellan breadth oscillator and summation index, built from the cached universe's
advances/declines, as (a) size tilt, (b) skip filter of the live setup and (c) a SPY next-week timing diagnostic.
Web idea (sources in data/lab_log.md). Pre-registered PRIMARY: size 1.25x if oscillator < 0 on the signal day else 0.75x,
multiplied with the live tilt and clipped to 0.5-1.5x. Choose on 2021-23, confirm on 2024-25; 2026 sealed. Backtest only."""
import datetime, statistics
from collections import defaultdict
import lab, sweep, challenger, research

def ad_series(AS):
    """date -> ratio-adjusted net advances (adv-dec)/(adv+dec)*1000 over universe stocks with a prior close."""
    adv, dec = defaultdict(int), defaultdict(int)
    for A in AS.values():
        c = A["c"]
        for i in range(1, len(c)):
            d = A["t"][i][:10]
            if c[i] > c[i-1]: adv[d] += 1
            elif c[i] < c[i-1]: dec[d] += 1
    return {d: (adv[d] - dec[d]) / (adv[d] + dec[d]) * 1000 for d in sorted(set(adv) | set(dec)) if adv[d] + dec[d] > 30}

def mcclellan(rana):
    """date -> (oscillator = EMA19 - EMA39 of RANA, summation index = running sum of the oscillator)."""
    out, e19, e39, s = {}, None, None, 0.0
    for d in sorted(rana):
        x = rana[d]
        e19 = x if e19 is None else e19 + 0.1 * (x - e19)
        e39 = x if e39 is None else e39 + 0.05 * (x - e39)
        o = e19 - e39; s += o; out[d] = (o, s)
    return out

def tilt(flat, tilted, mult):
    """Multiply each trade's live-tilt size by mult(t), clip the total to 0.5-1.5x."""
    out = []
    for b, s in zip(flat, tilted):
        m = (s["pnl_pct"] / b["pnl_pct"]) if b["pnl_pct"] else 1.0
        m = min(1.5, max(0.5, m * mult(b))); u = dict(b); u["pnl_pct"] = b["pnl_pct"] * m
        if "R" in u: u["R"] = b["R"] * m
        out.append(u)
    return out

def row(name, T, kw, cut):
    P = lab.portfolio(T, **kw); tt = P["trades"]
    l12 = research.stat([t for t in tt if t["t"] >= cut])
    st = lambda f: research.stat([t for t in tt if f(t["t"][:4])])["pf_pct"]
    ys = "/".join(str(st(lambda y, Y=Y: y == Y)) for Y in ("2021", "2022", "2023", "2024", "2025"))
    print(f"| {name} | {P['n']} | {P['win']} | {P['pf_pct']} | {P['ret_pct']} | {P['mdd']} | {l12['n']}/{l12['pf_pct']} | "
          f"{st(lambda y: '2021' <= y <= '2023')}/{st(lambda y: '2024' <= y <= '2025')} | {ys} |", flush=True)

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); S = lab.load_bars()["SPY"]
    last = S[-1]["t"][:10]; cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    M = mcclellan(ad_series(AS)); kw = challenger.DEF_PORT
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] <= "2025"]
    tl = challenger.stack3cap(flat)
    osc = lambda t: M.get(t["t"][:10], (0, 0))[0]; summ = lambda t: M.get(t["t"][:10], (0, 0))[1]
    early = sorted(osc(t) for t in flat if t["t"][:4] <= "2023"); q1, q2 = early[len(early)//3], early[2*len(early)//3]
    print(f"data through {last}; live trades 2021-25: {len(flat)}; osc on signals median {statistics.median(osc(t) for t in flat):.0f}, "
          f"share<0 {sum(osc(t) < 0 for t in flat)/len(flat):.2f}; early terciles {q1:.0f}/{q2:.0f}")
    print("| Variant | trades | win % | PF | ret % | DD % | L12 n/PF | PF 21-23/24-25 | PF 2021/22/23/24/25 |\n|---|---|---|---|---|---|---|---|---|")
    row("champion (live tilt)", tl, kw, cut)
    row("PRIMARY tilt 1.25x if osc<0 else 0.75x", tilt(flat, tl, lambda t: 1.25 if osc(t) < 0 else 0.75), kw, cut)
    row("tilt 1.25x if osc in early bottom third", tilt(flat, tl, lambda t: 1.25 if osc(t) <= q1 else 0.75), kw, cut)
    row("skip osc in early top third", [t for t in tl if osc(t) <= q2], kw, cut)
    row("skip summation index < 0", [t for t in tl if summ(t) >= 0], kw, cut)
    row("placebo tilt 1.25x if osc>=0", tilt(flat, tl, lambda t: 1.25 if osc(t) >= 0 else 0.75), kw, cut)
    # SPY next-5-session return by oscillator quintile (2021-2025, overlapping), diagnostic only
    sd = [b["t"][:10] for b in S]; sc = [b["c"] for b in S]
    obs = [(M[d][0], sc[k+5]/sc[k]-1) for k, d in enumerate(sd) if d in M and "2021" <= d[:4] <= "2025" and k+5 < len(sc)]
    obs.sort(); n = len(obs)
    print("SPY next-5d mean % by oscillator quintile (low->high):",
          [round(statistics.mean(r for _, r in obs[j*n//5:(j+1)*n//5])*100, 3) for j in range(5)])
    print("variants tried: 5 (PRIMARY + 3 + placebo) + 1 diagnostic (run168)")
