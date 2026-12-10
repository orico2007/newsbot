"""Champion vs challengers. Backtests the LIVE mean-reversion setup (champion) against variants on the cached price history
and writes data/challengers.md. It never touches rules.yaml or the bot: a challenger is only a suggestion until a human/Claude
reviews it and changes the live rules on purpose.

A challenger is flagged PROMOTE-CANDIDATE only if it beats the champion on profit factor, total return AND the last 12 months."""
import sys, pathlib, datetime
import lab, research, sweep, market
import portfolio_test as PT

orig_gate = sweep.gate_ok
def gate2(c, d, side, kind):
    return c["reg"].get(d) == "bull" if kind == "bullreg" else orig_gate(c, d, side, kind)
PT.gate_ok = gate2

def R(trig, extra, score, gate="spy200", exit_="prevhl", hold=7, stop=4.0, trend="s50_200"):
    return ("long", trend, trig, gate, extra, exit_, hold, stop, score)

A = dict(trig="r2_5&ibs_0.25", extra="atrpct4", score=90)
E = dict(trig="r2_10&ext_1.5atr", extra="price15", score=65)
F = dict(trig="r2_5", extra="nocrash", score=60)
G = dict(trig="down3_r2_20", extra="nocrash", score=55)

def ruleset(**kw):
    return [R(**x, **kw) for x in (A, E, F)]

DEF_PORT = dict(size_pct=10, max_pos=12, per_day=4)

def spy_3d():
    """date -> SPY 3-day % change (for dip-based position sizing variants)."""
    spy = lab.load_bars()["SPY"]
    return {spy[i]["t"][:10]: (spy[i]["c"] / spy[i-3]["c"] - 1) * 100 for i in range(3, len(spy))}

def dip_size(hi=1.5, lo=0.5, thr=-1.0):
    """Trade post-processor: scale each trade's size by hi when SPY 3d change < thr, else lo (lab run 19)."""
    def f(trades):
        F = spy_3d(); out = []
        for t in trades:
            d = F.get(t["t"][:10]); m = hi if (d is not None and d < thr) else lo
            u = dict(t); u["pnl_pct"] = t["pnl_pct"] * m
            if "R" in u: u["R"] = t["R"] * m
            out.append(u)
        return out
    return f
def disp_rank():
    """date -> trailing-250d percentile of the cross-sectional stdev of 1d returns (no look-ahead; lab runs 51-52)."""
    import statistics
    R = {}
    for bars in lab.load_bars().values():
        for i in range(1, len(bars)): R.setdefault(bars[i]["t"][:10], []).append(bars[i]["c"] / bars[i-1]["c"] - 1)
    D = {d: statistics.pstdev(v) * 100 for d, v in R.items() if len(v) >= 30}
    ds = sorted(D); rank = {}
    for i, d in enumerate(ds):
        w = [D[x] for x in ds[max(0, i-250):i]]
        rank[d] = sum(1 for x in w if x < D[d]) / len(w) if len(w) >= 60 else None
    return rank

def disp_tilt(trades, hi=1.25, lo=0.75):
    """Scale trade size by hi when dispersion percentile >= 0.5 else lo (PF is size-weighted)."""
    rk = disp_rank(); out = []
    for t in trades:
        r = rk.get(t["t"][:10]); m = hi if (r is not None and r >= .5) else lo
        u = dict(t); u["pnl_pct"] = t["pnl_pct"] * m
        if "R" in u: u["R"] = t["R"] * m
        out.append(u)
    return out

def spy_ibs():
    """date -> SPY close location in the day's range (0 = at low); known at the close (lab run 30)."""
    spy = lab.load_bars()["SPY"]; out = {}
    for b in spy:
        r = b["h"] - b["l"]; out[b["t"][:10]] = (b["c"] - b["l"]) / r if r else .5
    return out

def spyibs_tilt(trades, thr=0.3, hi=1.25, lo=0.75):
    """Scale trade size by hi when SPY signal-day IBS < thr else lo (PF is size-weighted; lab run 30)."""
    ib = spy_ibs(); out = []
    for t in trades:
        x = ib.get(t["t"][:10]); m = hi if (x is not None and x < thr) else lo
        u = dict(t); u["pnl_pct"] = t["pnl_pct"] * m
        if "R" in u: u["R"] = t["R"] * m
        out.append(u)
    return out

def spy_volratio():
    """date -> SPY volume / mean of previous 20 sessions' volume; known at the close (lab run 57)."""
    S = lab.load_bars()["SPY"]; out = {}
    for k in range(20, len(S)):
        a = [S[j].get("v") for j in range(k - 20, k)]
        if all(a) and S[k].get("v"): out[S[k]["t"][:10]] = S[k]["v"] / (sum(a) / 20)
    return out

def spyvol_tilt(trades, thr=1.1, hi=1.25, lo=0.75):
    """Scale trade size by hi when SPY signal-day volume ratio >= thr else lo (PF is size-weighted; lab run 57)."""
    vr = spy_volratio(); out = []
    for t in trades:
        x = vr.get(t["t"][:10]); m = hi if (x is not None and x >= thr) else lo
        u = dict(t); u["pnl_pct"] = t["pnl_pct"] * m
        if "R" in u: u["R"] = t["R"] * m
        out.append(u)
    return out

def stack3cap(base):
    """The live size tilt: the three 1.25x/0.75x flags multiplied, clipped to 0.5-1.5x (lab run 59). PF becomes size-weighted."""
    st3 = spyvol_tilt(spyibs_tilt(disp_tilt([dict(t) for t in base])))
    out = []
    for b, s3 in zip(base, st3):
        m = (s3["pnl_pct"] / b["pnl_pct"]) if b["pnl_pct"] else 1.0
        m = min(1.5, max(0.5, m)); u = dict(b); u["pnl_pct"] = b["pnl_pct"] * m
        if "R" in u: u["R"] = b["R"] * m
        out.append(u)
    return out

def live_like(AS, ctx, tilt=True, **change):
    """Trade list of the live mean-reversion setup: every live filter first and no pre-filter cooldown (lab runs 97, 99).
    Build new variants on this: change overrides lab_filteraudit.LIVE (trend, gate, breadth, vol, z, hold, stop)."""
    import lab_breadth, lab_sector, lab_filteraudit as FA
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    T = FA.build(AS, raw, **change)
    return stack3cap(T) if tilt else T

CHAMPION = "CHAMPION (live): A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, zreg20<-1.5, size tilt, hold 7, stop 4 ATR, 10% x 12, no pre-filter cooldown"
# rows whose trade list gets an advantage the live bot cannot have; never promotion candidates
REFERENCE_ONLY = {"lab run44: vol60>=1.75% setup, 20d regression-residual z < -1.5": "pre-filter cooldown that live lacks, run 97",
                  "lab run177: live setup, skip signals when SPY Ultimate Oscillator > 55.956": "cut was set using the test years, see the walk-forward row"}

VARIANTS = [   # name, rules, portfolio kwargs
    (CHAMPION, ruleset(), DEF_PORT, "live_like"),
    ("live setup without the size tilt", ruleset(), DEF_PORT, "live_like_flat"),
    ("previous champion: A+E+F, SPY>200d, breadth, peer rank, vol60>=1.75% (no zreg, no tilt)", ruleset(), DEF_PORT, "live_vol175"),
    ("previous champion: live setup without the volatility filter", ruleset(), DEF_PORT, "live"),
    ("previous champion: A+E+F, SPY>200d, no breadth filter, no sector rank", ruleset(), DEF_PORT),
    ("gate: strict bull regime", ruleset(gate="bullreg"), DEF_PORT),
    ("gate: none (always on)", ruleset(gate="none"), DEF_PORT),
    ("hold 5 days", ruleset(hold=5), DEF_PORT),
    ("hold 10 days", ruleset(hold=10), DEF_PORT),
    ("stop 3 ATR", ruleset(stop=3.0), DEF_PORT),
    ("stop 6 ATR", ruleset(stop=6.0), DEF_PORT),
    ("exit: close > MA5 instead of prior high", ruleset(exit_="ma5", hold=7), DEF_PORT),
    ("trend filter: only close > SMA200", ruleset(trend="s200"), DEF_PORT),
    ("add rule G (3 down days)", ruleset() + [R(**G)], DEF_PORT),
    ("A+E only", [R(**A), R(**E)], DEF_PORT),
    ("hold 8 days", ruleset(hold=8), DEF_PORT),
    ("hold 12 days", ruleset(hold=12), DEF_PORT),
    ("hold 15 days", ruleset(hold=15), DEF_PORT),
    ("hold 10 + strict bull gate", ruleset(hold=10, gate="bullreg"), DEF_PORT),
    ("hold 10 + stop 6 ATR", ruleset(hold=10, stop=6.0), DEF_PORT),
    ("A only", [R(**A)], DEF_PORT),
    ("A+E+F, 15 positions, 5/day", ruleset(), dict(size_pct=8, max_pos=15, per_day=5)),
    ("size 8% x 10, 3/day", ruleset(), dict(size_pct=8, max_pos=10, per_day=3)),
    ("size 12% x 10, 4/day", ruleset(), dict(size_pct=12, max_pos=10, per_day=4)),
    # lab run 7 (sector-peer weakness; see data/lab_log.md). Post-processors act on the champion's trade list.
    ("lab: only if sector peers 3d < 0%", ruleset(), DEF_PORT, "peers_lt0"),
    ("lab: rank by weakest sector peers first", ruleset(), DEF_PORT, "peers_rank"),
    ("lab: sector peers 3d < 0% and peers 20d > 0%", ruleset(), DEF_PORT, "peers_lt0_up20"),
    # lab run 10: champion + monthly ETF sector-momentum rotation sleeve (top 3 of 14 sector ETFs by 12-1m return, hold 21d), 18 slots shared
    ("lab: champion + sector-ETF rotation sleeve (top3 12-1m, monthly)", ruleset(), dict(size_pct=10, max_pos=18, per_day=6), "rot_sleeve"),
    # lab run 11: champion + bear-regime long sleeve (SPY<200d, stock>own 200d, rsi2<5, prevhl exit hold 7 stop 4 ATR), same 12 slots
    ("lab: champion + bear-regime long sleeve (SPY<200d, stock>200d, rsi2<5)", ruleset(), DEF_PORT, "bear_sleeve"),
    # lab run 12: only enter when >=10% of the universe has RSI2<10 on the signal day (market-wide washout, not an idiosyncratic dip)
    ("lab: only if >=10% of universe RSI2<10 (breadth washout)", ruleset(), DEF_PORT, "breadth10"),
    # lab run 13: NEW LIVE setup (breadth>=10% + weakest-peer rank) plus bear-regime long sleeve filtered by the same breadth>=10%
    ("lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%)", ruleset(), DEF_PORT, "live_bear10"),
    # lab run 8: PROMOTION CANDIDATE - live setup restricted to stocks whose 60d daily-return stdev >= 1.75% (see data/lab_log.md)
    # lab run 9: same vol>=1.75% filter with larger positions (15% x 8, 4/day): ret ~103% vs 60%, mdd 6.4% vs 5.9%
    # lab run 19: dip-scaled sizing on the previous-champion trade list (conditional promotion candidate; PF is size-weighted)
    ("LAB run19: size 1.5x if SPY 3d<-1% else 0.5x (PF is size-weighted)", ruleset(), DEF_PORT, dip_size(1.5, 0.5)),
    ("LAB run19: size 1.25x if SPY 3d<-1% else 0.75x (PF is size-weighted)", ruleset(), DEF_PORT, dip_size(1.25, 0.75)),
    ("lab: live setup + vol60>=1.75%, size 15% x 8", ruleset(), dict(size_pct=15, max_pos=8, per_day=4), "live_vol175"),
    # lab run 36: vol60>=1.75% setup minus the least-liquid third (20d dollar volume percentile < 1/3); see data/lab_log.md
    # lab run 52: live vol60>=1.75% setup with size tilt by cross-sectional dispersion percentile (PROMOTION CANDIDATE as a size rule; see data/lab_log.md)
    ("lab run52: live vol60>=1.75% setup, size 1.25x if dispersion pct>=0.5 else 0.75x (PF size-weighted)", ruleset(), DEF_PORT, "live_vol175_disp"),
    # lab run 30: live vol60>=1.75% setup with size tilt by SPY signal-day IBS (PROMOTION CANDIDATE as a size rule; see data/lab_log.md)
    ("lab run30: live vol60>=1.75% setup, size 1.25x if SPY day IBS<0.3 else 0.75x (PF size-weighted)", ruleset(), DEF_PORT, "live_vol175_spyibs"),
    # lab run 57: SPY signal-day volume ratio size tilt (PROMOTION CANDIDATE as a size rule; see data/lab_log.md)
    ("lab run57: live vol60>=1.75% setup, size 1.25x if SPY day volume >=1.1x its 20d avg else 0.75x (PF size-weighted)", ruleset(), DEF_PORT, "live_vol175_spyvol"),
    # lab run 31: both tilts stacked multiplicatively (see data/lab_log.md)
    ("lab run58: live vol60>=1.75% setup, STACKED 3 tilts (disp pct>=0.5, SPY IBS<0.3, SPY vol ratio>=1.1; each 1.25x/0.75x, multiplied; PF size-weighted)", ruleset(), DEF_PORT, "live_vol175_stack3"),
    ("lab run59: live vol60>=1.75% setup, STACKED 3 tilts with multiplier CLIPPED to 0.5-1.5x (PF size-weighted)", ruleset(), DEF_PORT, "live_vol175_stack3cap"),
    ("lab run31: live vol60>=1.75% setup, STACKED tilts (disp pct>=0.5 and SPY IBS<0.3, each 1.25x/0.75x, multiplied; PF size-weighted)", ruleset(), DEF_PORT, "live_vol175_stack"),
    ("lab run36: vol60>=1.75% setup, skip bottom-third 20d dollar volume", ruleset(), DEF_PORT, "live_vol175_dvol"),
    # lab run 44: vol60>=1.75% setup + 20d linear-regression residual z < -1.5 (PROMOTION CANDIDATE; see data/lab_log.md)
    ("lab run44: vol60>=1.75% setup, 20d regression-residual z < -1.5", ruleset(), DEF_PORT, "live_vol175_zreg"),
    # lab run 52: live vol60>=1.75% setup + volatility-contraction Donchian-20 breakout sleeve (COMPLEMENT candidate; see data/lab_log.md)
    ("lab run52b: live vol60>=1.75% setup + contraction D20 breakout sleeve (r10<=0.8*r60, vol>1.5x, hold 10)", ruleset(), DEF_PORT, "live_vol175_vcb"),
    # lab run 152 (watch items): fresh = none of A/E/F fired for that stock in the previous 2 sessions (see data/lab_log.md)
    ("lab run152: live setup, only fresh signals (no A/E/F trigger in prior 2 sessions)", ruleset(), DEF_PORT, "fresh_only"),
    ("lab run152: live setup, size 1.25x if fresh signal else 0.75x, clipped with the live tilt (PF size-weighted)", ruleset(), DEF_PORT, "fresh_tilt"),
    # lab run 177: skip signals when SPY Ultimate Oscillator(7/14/28) is in its top third (>55.956); see data/lab_log.md
    ("lab run177: live setup, skip signals when SPY Ultimate Oscillator > 55.956", ruleset(), DEF_PORT, "spy_uo_skip"),
    # same rule with a walk-forward cut (top third of earlier signals only); this is the row that can count toward promotion
    ("lab run177 walk-forward: skip when SPY Ultimate Oscillator is in the top third of earlier signals", ruleset(), DEF_PORT, "spy_uo_wf"),
    # lab run 187: age of the market washout (consecutive sessions with >=10% of the universe at RSI2<10); see data/lab_log.md
    ("lab run187: live setup, size 1.25x from the 2nd washout session else 0.75x, clipped with the live tilt (PF size-weighted)", ruleset(), DEF_PORT, "washage_tilt"),
]

def vol60(A, i):
    """Std-dev (in %) of the last 60 daily close-to-close returns ending at index i, or None."""
    if i is None or i < 61: return None
    r = [A["c"][j] / A["c"][j - 1] - 1 for j in range(i - 59, i + 1)]; m = sum(r) / 60
    return (sum((x - m) ** 2 for x in r) / 59) ** 0.5 * 100

def post(T, kind, F):
    """Optional post-processing of a trade list using sector-peer features (lab_sector.feats)."""
    g = lambda t: F.get((t["sym"], t["t"]))
    if kind == "peers_lt0": return [t for t in T if g(t) and g(t)["m3"] < 0]
    if kind == "peers_lt0_up20": return [t for t in T if g(t) and g(t)["m3"] < 0 and g(t)["m20"] > 0]
    if kind == "peers_rank": return [dict(t, score=-g(t)["m3"]) for t in T if g(t)]
    return T

def run():
    AS, ctx = sweep.load_all()
    spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    rows = []
    F = None
    for v in VARIANTS:
        name, rules, kw = v[:3]; T0 = PT.gen(AS, ctx, rules)
        if len(v) > 3 and v[3] in ("live_like", "live_like_flat"):
            T0 = live_like(AS, ctx, tilt=v[3] == "live_like")
        elif len(v) > 3 and v[3] == "spy_uo_skip":
            import lab_uofi
            T0 = lab_uofi.variant(AS, ctx)
        elif len(v) > 3 and v[3] == "spy_uo_wf":
            import lab_uowf
            T0 = lab_uowf.variant(AS, ctx)
        elif len(v) > 3 and v[3] == "washage_tilt":
            import lab_washage2
            T0 = lab_washage2.variant(AS, ctx)
        elif len(v) > 3 and v[3] in ("fresh_only", "fresh_tilt"):
            import lab_confluence
            T0 = lab_confluence.variant(AS, ctx, v[3])
        elif len(v) > 3 and v[3] == "bear_sleeve":
            import lab_bear
            T0 = T0 + lab_bear.bear_long(AS, ctx)
        elif len(v) > 3 and v[3] == "live":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            ok = lambda t: B.get(t["t"][:10], (0, 0))[0] >= 0.10
            T0 = [dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t for t in T0 if ok(t)]
        elif len(v) > 3 and v[3] == "live_vol175":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            T0 = [dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)]
        elif len(v) > 3 and v[3] == "live_vol175_disp":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            T0 = disp_tilt([dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)])
        elif len(v) > 3 and v[3] == "live_vol175_spyvol":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            T0 = spyvol_tilt([dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)])
        elif len(v) > 3 and v[3] == "live_vol175_spyibs":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            T0 = spyibs_tilt([dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)])
        elif len(v) > 3 and v[3] == "live_vol175_stack3":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            T0 = spyvol_tilt(spyibs_tilt(disp_tilt([dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)])))
        elif len(v) > 3 and v[3] == "live_vol175_stack3cap":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            base = [dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                    for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)]
            T0 = stack3cap(base)
        elif len(v) > 3 and v[3] == "live_vol175_stack":
            import lab_breadth, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            T0 = spyibs_tilt(disp_tilt([dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)]))
        elif len(v) > 3 and v[3] == "live_vol175_dvol":
            import lab_breadth, lab_sector, lab_dvol
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            DV = lab_dvol.dv_table(lab.load_bars(), AS)
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                p_ = lab_dvol.dv_pct(DV, t["sym"], t["t"][:10])
                return v_ is not None and v_ >= 1.75 and p_ is not None and p_ >= 1 / 3
            T0 = [dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)]
        elif len(v) > 3 and v[3] == "live_vol175_vcb":
            import lab_breadth, lab_sector, lab_vcb
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                v_ = vol60(AS[t["sym"]], IX[t["sym"]].get(t["t"][:10]))
                return v_ is not None and v_ >= 1.75
            live_ = [dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                     for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)]
            T0 = live_ + lab_vcb.trades(AS, lab_vcb.signals(AS, ctx, contr=0.8, volx=1.5), 10)
        elif len(v) > 3 and v[3] == "live_vol175_zreg":
            import lab_breadth, lab_sector, lab_zscore
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            IX = {s_: {d: i for i, d in enumerate(A["t"])} for s_, A in AS.items()}
            def hv(t):
                i_ = IX[t["sym"]].get(t["t"][:10]); v_ = vol60(AS[t["sym"]], i_)
                return v_ is not None and v_ >= 1.75 and i_ is not None and i_ >= 20 and lab_zscore.zreg(AS[t["sym"]], i_, 20) < -1.5
            T0 = [dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10 and hv(t)]
        elif len(v) > 3 and v[3] == "live_bear10":
            import lab_breadth, lab_bear, lab_sector
            B = lab_breadth.breadth_series(AS); F = lab_sector.feats(AS)
            ok = lambda t: B.get(t["t"][:10], (0, 0))[0] >= 0.10
            T0 = [dict(t, score=-F[(t["sym"], t["t"])]["m3"]) if (t["sym"], t["t"]) in F else t
                  for t in T0 + lab_bear.bear_long(AS, ctx) if ok(t)]
        elif len(v) > 3 and v[3] == "breadth10":
            import lab_breadth
            B = lab_breadth.breadth_series(AS)
            T0 = [t for t in T0 if B.get(t["t"][:10], (0, 0))[0] >= 0.10]
        elif len(v) > 3 and v[3] == "rot_sleeve":
            import lab_rotation
            T0 = T0 + lab_rotation.rotation(lab.load_bars(), list(market.SECTORS), 252, 21, 3, False, ctx=ctx)
        elif len(v) > 3 and callable(v[3]):
            T0 = v[3](T0)
        elif len(v) > 3:
            if F is None:
                import lab_sector; F = lab_sector.feats(AS)
            T0 = post(T0, v[3], F)
        P = lab.portfolio(T0, **kw)
        T = P["trades"]; l12 = research.stat([t for t in T if t["t"] >= cut])
        ys = {y: research.stat([t for t in T if t["t"][:4] == y])["pf_pct"] for y in sorted({t["t"][:4] for t in T})}
        rows.append(dict(name=name, n=P["n"], win=P["win"], pf=P["pf_pct"], ret=P["ret_pct"], mdd=P["mdd"], sharpe=P["sharpe"],
                         l12_n=l12["n"], l12_pf=l12["pf_pct"], l12_win=l12["win"], years=ys))
        print(rows[-1]["name"], rows[-1]["pf"], rows[-1]["ret"], flush=True)
    return rows, last

def markdown(rows, last):
    ch = rows[0]
    L = [f"# Champion vs challengers (data through {last})", "",
         "Backtests only. The live bot is **not** changed by this file. A challenger marked PROMOTE-CANDIDATE beat the champion on profit factor, total return, the last 12 months and all but at most one of the non-2022 years; it still needs review before it goes live.", "",
         "Champion baseline reset 2026-11-30: it now includes the regression-z filter and the size tilt (both live) and drops the pre-filter cooldown live does not have; earlier PROMOTE-CANDIDATE flags were against an older setup and do not count toward the 3 consecutive weekly runs. Rows other than the first two are built with that cooldown. The live market gate and news veto are not modelled; PF with a size tilt is size-weighted.", "",
         "| Variant | Trades | Win % | PF | Return % | Max DD % | Sharpe | Last 12m n | Last 12m win % | Last 12m PF | Verdict |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        yrs = [y for y in ch["years"] if y != "2022" and r["years"].get(y) is not None]
        beat = sum(1 for y in yrs if r["years"][y] > ch["years"][y])
        r["beat"] = f"{beat}/{len(yrs)}"
        v = "champion" if r is ch else ("PROMOTE-CANDIDATE" if r["pf"] > ch["pf"] * 1.03 and r["ret"] > ch["ret"] and r["l12_pf"] > ch["l12_pf"] and beat >= len(yrs) - 1 else "")
        if r is not ch and r["name"] in REFERENCE_ONLY: v = f"reference only ({REFERENCE_ONLY[r['name']]})"
        if v == "" and r is not ch: v = f"better in {beat}/{len(yrs)} years"
        L.append(f"| {r['name']} | {r['n']} | {r['win']} | {r['pf']} | {r['ret']} | {r['mdd']} | {r['sharpe']} | {r['l12_n']} | {r['l12_win']} | {r['l12_pf']} | {v} |")
    L += ["", "## Profit factor by year", "", "| Variant | " + " | ".join(sorted(ch["years"])) + " |", "|---|" + "---|" * len(ch["years"])]
    for r in rows: L.append(f"| {r['name']} | " + " | ".join(str(r["years"].get(y, "")) for y in sorted(ch["years"])) + " |")
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    rows, last = run()
    out = pathlib.Path("data/challengers.md"); out.parent.mkdir(exist_ok=True); out.write_text(markdown(rows, last), encoding="utf-8")
    print(out.read_text(encoding="utf-8"))
