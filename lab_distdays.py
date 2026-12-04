"""Lab run 134 (2026-12-04): classic market-timing signals as conditioners of the live mean-reversion setup (web idea):
O'Neil/IBD distribution days and follow-through day on SPY, and a Zweig-style breadth thrust on the cached stocks.
Rules fixed before the first run. 2026 sealed. Backtest only."""
import statistics
import lab, sweep, challenger, research, market
import portfolio_test as PT

END = "2026"

def dist_count(spy, drop=0.2, window=25, expire=5.0, vol=None):
    """date -> live distribution days: close down >= drop% on higher volume than the day before, counted for `window`
    sessions, removed once a later close is `expire`% above that day's close. Uses bars up to the date only."""
    c = [b["c"] for b in spy]; v = vol or [b["v"] for b in spy]; live, out = [], {}
    for i in range(1, len(spy)):
        live = [k for k in live if i - k < window and c[i] < c[k] * (1 + expire / 100)]
        if (c[i] / c[i - 1] - 1) * 100 <= -drop and v[i] > v[i - 1]: live.append(i)
        out[spy[i]["t"][:10]] = len(live)
    return out

def ftd_state(spy, corr=7.0, look=63, gain=1.25, min_day=4, vol=None):
    """date -> 'up' (confirmed) or 'corr'. A correction starts when the close is `corr`% under the highest close of the
    last `look` sessions. It ends on a follow-through day: day >= min_day of a rally attempt, close up >= gain% on higher
    volume. After that, a close under the rally low restarts the correction; a new correction needs a fresh `corr`% fall
    measured from closes since the follow-through."""
    c = [b["c"] for b in spy]; v = vol or [b["v"] for b in spy]
    state, low, day, floor, since, out = "up", None, 0, None, 0, {}
    for i, b in enumerate(spy):
        if state == "up":
            peak = max(c[max(since, i - look + 1):i + 1])
            if c[i] <= peak * (1 - corr / 100) or (floor is not None and c[i] < floor):
                state, low, day, floor = "corr", b["l"], 0, None
        elif b["l"] < low and not (c[i] > c[i - 1]):          # new low on a down close: attempt over
            low, day = b["l"], 0
        else:
            if b["l"] < low: low, day = b["l"], 0             # undercut but closed up: this is a new day 1
            if day: day += 1
            elif c[i] > c[i - 1]: day = 1
            if day >= min_day and (c[i] / c[i - 1] - 1) * 100 >= gain and v[i] > v[i - 1]:
                state, floor, since = "up", low, i
        out[b["t"][:10]] = state
    return out

def thrusts(bars_by, lo=0.40, hi=0.615, within=10, span=10):
    """dates on which the `span`-day EMA of advancers/(advancers+decliners) crosses above `hi` no more than `within`
    sessions after being below `lo` (Zweig). Computed on the cached single stocks, not the NYSE."""
    up, tot = {}, {}
    for s, bars in bars_by.items():
        if s not in market.SECTOR_OF: continue
        for i in range(1, len(bars)):
            d = bars[i]["t"][:10]; x = bars[i]["c"] - bars[i - 1]["c"]
            if x: tot[d] = tot.get(d, 0) + 1; up[d] = up.get(d, 0) + (x > 0)
    days = sorted(d for d in tot if tot[d] >= 50)
    ema, last_low, out, armed = None, None, [], False
    for k, d in enumerate(days):
        r = up[d] / tot[d]; ema = r if ema is None else ema + 2 / (span + 1) * (r - ema)
        if k < span: continue
        if ema < lo: last_low, armed = k, True
        elif ema > hi and armed and k - last_low <= within: out.append(d); armed = False
    return out

def pf(T): return research.stat(T)["pf_pct"] if T else None

def row(name, T):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    a = [t for t in tt if t["t"][:4] <= "2023"]; b = [t for t in tt if t["t"][:4] >= "2024"]
    yrs = " ".join(f"{pf([t for t in tt if t['t'][:4] == y])}({sum(t['t'][:4] == y for t in tt)})" for y in ("2021", "2022", "2023", "2024", "2025"))
    print(f"{name:42} n={P['n']:4} win={P['win']:5} pf={P['pf_pct']:5} ret={P['ret_pct']:6} dd={P['mdd']:4} | {pf(a)} / {pf(b)} | {yrs}")
    return P

def timing(spy, flat, cost=0.05):
    """hold SPY from each close to the next unless flat(date) is True. Returns (total %, max DD %, share invested)."""
    eq = peak = 1.0; dd = 0.0; held = False; n = inv = 0
    for i in range(len(spy) - 1):
        d, nxt = spy[i]["t"][:10], spy[i + 1]["t"][:10]
        if not "2020-07" <= d[:7] or nxt >= END: continue
        want = not flat(d)
        if want != held: eq *= 1 - cost / 100; held = want
        if want: eq *= spy[i + 1]["c"] / spy[i]["c"]; inv += 1
        n += 1; peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
    return round((eq - 1) * 100, 1), round(dd * 100, 1), round(inv / n, 2)

def fwd(spy, cond, h=10):
    """(days, mean h-day forward SPY % return, share positive) over days where cond(date), entries before END."""
    r = [(spy[i + h]["c"] / spy[i]["c"] - 1) * 100 for i in range(60, len(spy) - h)
         if spy[i + h]["t"][:10] < END and cond(spy[i]["t"][:10])]
    return (len(r), round(statistics.mean(r), 2), round(sum(x > 0 for x in r) / len(r), 2)) if r else (0, None, None)

def universe_volume(bars_by, spy):
    tot = {}
    for s, bars in bars_by.items():
        if s not in market.SECTOR_OF: continue
        for b in bars: tot[b["t"][:10]] = tot.get(b["t"][:10], 0) + b["v"] * b["c"]
    return [tot.get(b["t"][:10], 0) for b in spy]

def main():
    import lab_filteraudit as FA
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    B = lab.load_bars(); spy = B["SPY"]
    live = [t for t in challenger.live_like(AS, ctx) if "2021" <= t["t"][:4] < END]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if "2021" <= t["t"][:4] < END]
    print("data through", spy[-1]["t"][:10], "(2026 dropped)")
    uv = universe_volume(B, spy)
    DC = dist_count(spy); DCu = dist_count(spy, vol=uv); FS = ftd_state(spy); FSu = ftd_state(spy, vol=uv)
    row("LIVE ref (tilted)", live); row("LIVE ref (flat)", flat)

    def cond(name, flag):
        on = [t for t in live if flag(t["t"][:10])]; off = [t for t in live if not flag(t["t"][:10])]
        print(f"-- {name}: flagged {len(on)}, other {len(off)}")
        if on: row("  flagged signals only", on)
        row("  skip flagged", off)
        row("  half size when flagged", [dict(t, pnl_pct=t["pnl_pct"] * (0.5 if flag(t["t"][:10]) else 1)) for t in live])
        row("  flat size: skip flagged", [t for t in flat if not flag(t["t"][:10])])
        return off

    primary = cond("PRIMARY dist days >= 5", lambda d: DC.get(d, 0) >= 5)
    for k in (3, 4, 6): cond(f"dist days >= {k}", lambda d: DC.get(d, 0) >= k)
    cond("dist days >= 5, universe $ volume", lambda d: DCu.get(d, 0) >= 5)
    cond("FTD state = correction", lambda d: FS.get(d) == "corr")
    cond("FTD state = correction, universe $ volume", lambda d: FSu.get(d) == "corr")
    TH = thrusts(B); idx = {b["t"][:10]: i for i, b in enumerate(spy)}
    recent = {spy[j]["t"][:10] for d in TH if d in idx for j in range(idx[d], min(idx[d] + 63, len(spy)))}
    print("breadth thrust dates:", [d for d in TH if d < END])
    cond("within 63 sessions of a breadth thrust", lambda d: d in recent)

    print("-- signal distribution of the count over live signals")
    for k in range(0, 11):
        T = [t for t in flat if DC.get(t["t"][:10]) == k]
        if T: print(f"  count {k}: n={len(T)} pf={pf(T)} avg={round(statistics.mean(t['pnl_pct'] for t in T), 2)}")

    print("-- SPY itself, 2020-07..2025 (days, mean 10d forward %, share up)")
    for name, c in [("all", lambda d: True), ("count>=5", lambda d: DC.get(d, 0) >= 5), ("count<=2", lambda d: DC.get(d, 0) <= 2),
                    ("FTD correction", lambda d: FS.get(d) == "corr"), ("FTD up", lambda d: FS.get(d) == "up"),
                    ("63d after thrust", lambda d: d in recent)]:
        print(f"  {name:16} {fwd(spy, c)}  21d {fwd(spy, c, 21)}")
    print("-- SPY timing (total %, max DD %, share invested)")
    print("  buy and hold      ", timing(spy, lambda d: False))
    for k in (4, 5, 6): print(f"  flat if count>={k}  ", timing(spy, lambda d: DC.get(d, 0) >= k))
    print("  flat in FTD corr  ", timing(spy, lambda d: FS.get(d) == "corr"))

    print("-- placebo (random day-thinning of the flat live list, 1000 draws)")
    for name, flag in [("skip count>=5", lambda d: DC.get(d, 0) >= 5), ("skip FTD corr", lambda d: FS.get(d) == "corr")]:
        keep = [t for t in flat if not flag(t["t"][:10])]
        if 0 < len(keep) < len(flat): print(" ", name, FA.placebo(keep, flat, True))

if __name__ == "__main__":
    main()
