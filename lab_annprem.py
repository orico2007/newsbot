"""Lab run 132 (2026-12-03): the earnings ANNOUNCEMENT PREMIUM with report dates predicted from price/volume (web idea:
Frazzini & Lamont, NBER w13090). No earnings dates are cached, so an "announcement-like day" is a volume + move spike, and a
report is expected one year after such a day. Monthly sleeve and short event-window trades. 2026 sealed. Backtest only."""
import random, statistics
import lab, sweep, challenger, research
import portfolio_test as PT

VOL_K, MOVE_K, COOL = 1.8, 1.5, 40   # volume vs prior 20d average, move vs prior 60d daily stdev, min days between events
YEAR, QTR = 252, 63
END = "2026"

def events(A):
    """indices of announcement-like days; causal (uses only bars up to the day itself)."""
    c, v = A["c"], A["v"]; out = []
    for i in range(61, len(c)):
        if out and i - out[-1] < COOL: continue
        av = sum(v[i - 20:i]) / 20
        if not av or v[i] < VOL_K * av: continue
        sd = statistics.pstdev([c[j] / c[j - 1] - 1 for j in range(i - 60, i)])
        if abs(c[i] / c[i - 1] - 1) >= MOVE_K * sd: out.append(i)
    return out

def hit_rate(AS, EV, lag, half=5):
    """share of predictions (event + lag, +/- half days) that contain a new event; and the unconditional share."""
    hit = n = 0; base_hit = base_n = 0
    for s, A in AS.items():
        ev = set(EV[s]); last = len(A["c"]) - half - 1
        def has(m): return any(j in ev for j in range(m - half, m + half + 1))
        for e in EV[s]:
            if e + lag <= last and A["t"][e + lag] < END: n += 1; hit += has(e + lag)
        for m in range(61 + lag, last):
            if A["t"][m] < END: base_n += 1; base_hit += has(m)
    return hit / n, base_hit / base_n, n

def month_ends(A):
    """{'YYYY-MM': index of the last bar of that month}, complete months only (the final month is left out)."""
    out = {}
    for i, d in enumerate(A["t"]): out[d[:7]] = i
    out.pop(A["t"][-1][:7], None)
    return out

def prev_month(m, k=1):
    y, mo = int(m[:4]), int(m[5:7]) - 1 - k
    return f"{y + mo // 12}-{mo % 12 + 1:02}"

def concentration(vol_by_month, ev_months, m):
    """share of volume traded in announcement months over the (up to) 48 months ending 3 months before m, divided by the
    share of months that were announcement months (1 = no concentration). None if under 9 months of history."""
    window = [x for x in (prev_month(m, k) for k in range(3, 51)) if x in vol_by_month]
    ann = [x for x in window if x in ev_months]
    if len(window) < 9 or not ann: return None
    return (sum(vol_by_month[x] for x in ann) / sum(vol_by_month[x] for x in window)) / (len(ann) / len(window))

def monthly_rows(AS, EV, slip=sweep.SLIP):
    """one row per stock-month: return from the prior month-end close to this month-end close, after costs."""
    rows = []
    for s, A in AS.items():
        ME = month_ends(A); ev_m = {A["t"][e][:7] for e in EV[s]}
        vm = {}
        for i, d in enumerate(A["t"]): vm[d[:7]] = vm.get(d[:7], 0) + A["v"][i]
        for m, j in ME.items():
            p = prev_month(m)
            if p not in ME or not "2021" <= m < END: continue
            r = (A["c"][j] * (1 - slip / 100) / (A["c"][ME[p]] * (1 + slip / 100)) - 1) * 100
            rows.append(dict(sym=s, m=m, r=r, expected=prev_month(m, 12) in ev_m, conc=concentration(vm, ev_m, m)))
    return rows

def book(rows, pick):
    """equal-weight monthly return of the picked stocks (cash if none)."""
    by = {}
    for x in rows: by.setdefault(x["m"], []).append(x)
    out, names, trades = {}, [], []
    for m in sorted(by):
        P = pick(by[m]); names.append(len(P)); trades += P
        out[m] = statistics.mean(x["r"] for x in P) if P else 0.0
    return out, statistics.mean(names), trades

def top_conc(xs, frac=1 / 3):
    E = sorted((x for x in xs if x["expected"] and x["conc"] is not None), key=lambda x: -x["conc"])
    return E[:max(1, round(len(E) * frac))] if E else []

def curve(ser):
    eq = peak = 1.0; dd = 0.0
    for m in sorted(ser):
        eq *= 1 + ser[m] / 100; peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
    v = list(ser.values()); sd = statistics.pstdev(v)
    gain = sum(x for x in v if x > 0); loss = -sum(x for x in v if x < 0)
    yrs = {}
    for m in sorted(ser): yrs[m[:4]] = yrs.get(m[:4], 1) * (1 + ser[m] / 100)
    return dict(ret=(eq - 1) * 100, dd=dd * 100, sh=statistics.mean(v) / sd * 12 ** .5 if sd else 0,
                mpf=gain / loss if loss else 99, yrs={y: round((x - 1) * 100, 1) for y, x in yrs.items()},
                mpf_y={y: round(sum(ser[m] for m in ser if m[:4] == y and ser[m] > 0) /
                                max(1e-9, -sum(ser[m] for m in ser if m[:4] == y and ser[m] < 0)), 2) for y in yrs})

def tstat(a, b):
    d = [a[m] - b[m] for m in sorted(a)]
    return statistics.mean(d), statistics.mean(d) / (statistics.stdev(d) / len(d) ** .5)

def window_trades(AS, EV, lag=YEAR, lead=5, hold=10, trend=False, stop=4.0):
    """buy at the close `lead` sessions before the predicted report (event + lag), time exit after `hold` sessions."""
    out = []
    for s, A in AS.items():
        free = 0
        for e in EV[s]:
            i = e + lag - lead
            if i < max(free, 200) or i >= len(A["c"]) - 1 or not "2021" <= A["t"][i] < END: continue
            if trend and not A["c"][i] > A["s200"][i]: continue
            r = sweep.sim(A, i, "long", stop, "time", hold)
            if not r or r["te"] >= END: continue
            av = sum(A["v"][e - 20:e]) / 20
            out.append(dict(r, sym=s, i=i, t_exit=r["te"], side="long", score=A["v"][e] / av)); free = i + r["held"]
    return out

def show(name, T):
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    st = lambda a, b: (research.stat([t for t in tt if a <= t["t"][:4] <= b])["pf_pct"]
                       if any(a <= t["t"][:4] <= b for t in tt) else None)
    ys = {y: st(y, y) for y in sorted({t["t"][:4] for t in tt})}
    print(f"{name:42} n={P['n']:4} win={P['win']:5} PF={P['pf_pct']:5} avg={P['avg_pct']:6} ret={P['ret_pct']:5} mdd={P['mdd']:4} | "
          f"21-23 {st('2021','2023')} 24-25 {st('2024','2025')} | L12(2025) {st('2025','2025')} | {ys}")
    return P

def champion_monthly(trades):
    m = {}
    for t in trades: m[t["t_exit"][:7]] = m.get(t["t_exit"][:7], 0) + t["pnl_pct"] * 0.10
    return m

if __name__ == "__main__":
    AS, ctx = sweep.load_all()
    EV = {s: events(A) for s, A in AS.items()}
    print("stocks", len(AS), "events per stock-year",
          round(sum(len(EV[s]) / ((len(AS[s]["c"]) - 61) / 252) for s in AS) / len(AS), 2))
    for lag in (YEAR, QTR):
        h, b, n = hit_rate(AS, EV, lag)
        print(f"date proxy lag {lag}: predicted window (+/-5d) holds an event {h:.1%} vs any window {b:.1%} (n={n})")

    rows = monthly_rows(AS, EV)
    print("\n== monthly sleeve, 2021-2025")
    books = {"PRIMARY expected announcers": lambda xs: [x for x in xs if x["expected"]],
             "expected, top-third volume concentration": top_conc,
             "control: NOT expected": lambda xs: [x for x in xs if not x["expected"]],
             "control: whole universe": lambda xs: xs}
    res = {}
    for nm, pick in books.items():
        ser, k, tr = book(rows, pick); C = curve(ser); res[nm] = ser
        print(f"{nm:42} stock-months={len(tr):5} names/mo={k:5.1f} win={100 * sum(x['r'] > 0 for x in tr) / len(tr):.1f} "
              f"mPF={C['mpf']:.2f} ret={C['ret']:.1f} mdd={C['dd']:.1f} sh={C['sh']:.2f} L12(2025)={C['yrs'].get('2025')} "
              f"ret/yr={C['yrs']} mPF/yr={C['mpf_y']}")
    for nm in list(books)[:2]:
        for ctl in list(books)[2:]:
            d, t = tstat(res[nm], res[ctl])
            e = tstat({m: v for m, v in res[nm].items() if m < "2024"}, res[ctl])
            l = tstat({m: v for m, v in res[nm].items() if m >= "2024"}, res[ctl])
            print(f"  {nm} minus {ctl}: {d:+.2f}%/mo t={t:.2f} | 21-23 {e[0]:+.2f} t={e[1]:.2f} | 24-25 {l[0]:+.2f} t={l[1]:.2f}")

    print("\n== event-window trades (portfolio 10% x 12, 4/day)")
    V = [("W10: 5d before anniversary, hold 10", {}), ("W4: runup only, exit day before", dict(hold=4)),
         ("Q10: 5d before last quarter +63, hold 10", dict(lag=QTR)), ("W10 + close>SMA200", dict(trend=True))]
    print("variants this run: 6 (2 monthly + 4 window)")
    for nm, kw in V:
        T = window_trades(AS, EV, **kw); show(nm, T)
        print(f"      all signals n={len(T)} avg {statistics.mean(t['pnl_pct'] for t in T):.3f}%")
        base = []
        for shift in (-40, -25, 25, 40):   # same stocks and holding rule, deliberately wrong dates
            S = window_trades(AS, EV, **dict(kw, lag=kw.get("lag", YEAR) + shift))
            base.append((shift, round(statistics.mean(t["pnl_pct"] for t in S), 3)))
        print(f"      wrong-date placebo avg % by shift: {base}")

    print("\n== with the champion (champion keeps slot priority; PF size-weighted)")
    PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] < END]
    C = show("champion", champ)
    cm = champion_monthly(C["trades"])
    ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    for nm, kw in V[:2]:
        T = window_trades(AS, EV, **kw)
        show("champion + " + nm, [dict(t, score=t["score"] + 1000) for t in champ] + T)
        sm = champion_monthly(lab.portfolio(T, **challenger.DEF_PORT)["trades"])
        print(f"      monthly correlation with champion {statistics.correlation([cm.get(m, 0) for m in ms], [sm.get(m, 0) for m in ms]):.2f}")
    for nm in list(books)[:2]:
        print(f"  monthly correlation champion vs {nm}: "
              f"{statistics.correlation([cm.get(m, 0) for m in ms], [res[nm].get(m, 0) for m in ms]):.2f}")

def followup():
    """POST-HOC checks of the one window variant that looked positive (previous quarter + 63 sessions)."""
    AS, ctx = sweep.load_all(); EV = {s: events(A) for s, A in AS.items()}
    base_T = window_trades(AS, EV, lag=QTR)
    avg = lambda T, a="0", b="9": statistics.mean(t["pnl_pct"] for t in T if a <= t["t"][:4] <= b)
    print("== offset profile: entry = event + k sessions, hold 10 (k=58 is the tested variant)")
    for k in range(23, 109, 5):
        T = window_trades(AS, EV, lag=k + 5)
        print(f"  k={k:3} n={len(T):4} avg={avg(T):6.3f} 21-23={avg(T, '2021', '2023'):6.3f} 24-25={avg(T, '2024', '2025'):6.3f}")
    print("== neighbours (lead, hold)")
    for lead, hold in ((3, 10), (8, 10), (5, 5), (5, 15), (3, 5), (1, 3)):
        show(f"Q lead {lead} hold {hold}", window_trades(AS, EV, lag=QTR, lead=lead, hold=hold))
    rng = random.Random(7)
    pools = {}
    for s, A in AS.items():
        for i in range(200, len(A["c"]) - 1):
            y = A["t"][i][:4]
            if "2021" <= y < END:
                r = sweep.sim(A, i, "long", 4.0, "time", 10)
                if r and r["te"] < END: pools.setdefault((s, y), []).append(r["pnl_pct"])
    print("== placebo: same stock and year, random entry day, 2000 draws")
    for a, b in (("2021", "2025"), ("2021", "2023"), ("2024", "2025")) + tuple((str(y), str(y)) for y in range(2021, 2026)):
        T = [t for t in base_T if a <= t["t"][:4] <= b]
        null = [statistics.mean(rng.choice(pools[(t["sym"], t["t"][:4])]) for t in T) for _ in range(2000)]
        real = statistics.mean(t["pnl_pct"] for t in T)
        print(f"  {a}-{b}: n={len(T)} avg {real:.3f} vs null median {statistics.median(null):.3f}; beats {100 * sum(x < real for x in null) / 2000:.1f}%")
    print("== by direction of the event day, and without the stock's top contributors")
    for nm, up in (("after an UP spike", True), ("after a DOWN spike", False)):
        S = []
        for t in base_T:
            A = AS[t["sym"]]; e = t["i"] + 5 - QTR
            if (A["c"][e] > A["c"][e - 1]) == up: S.append(t)
        show(nm, S)
    tot = {}
    for t in base_T: tot[t["sym"]] = tot.get(t["sym"], 0) + t["pnl_pct"]
    top = sorted(tot, key=lambda s: -tot[s])[:5]
    show(f"drop top-5 names {top}", [t for t in base_T if t["sym"] not in top])
    PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] < END]
    print("== with the champion")
    C = show("champion", champ)
    P = show("champion + Q10", [dict(t, score=t["score"] + 1000) for t in champ] + base_T)
    S = show("Q10 alone", base_T)
    cm, sm = champion_monthly(C["trades"]), champion_monthly(S["trades"])
    ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    print("  monthly correlation", round(statistics.correlation([cm.get(m, 0) for m in ms], [sm.get(m, 0) for m in ms]), 2))
    # daily marked-to-market, against holding the universe with the same average exposure
    spy = lab.load_bars()["SPY"]; days = [x["t"][:10] for x in spy if "2021" <= x["t"][:4] < END]
    uni = {d: [] for d in days}
    for A in AS.values():
        for i in range(1, len(A["c"])):
            if A["t"][i] in uni: uni[A["t"][i]].append(A["c"][i] / A["c"][i - 1] - 1)
    ret, inv = {d: 0.0 for d in days}, {d: 0.0 for d in days}
    for t in S["trades"]:
        A = AS[t["sym"]]; i = t["i"]; entry = A["c"][i] * (1 + sweep.SLIP / 100); prev = 0.0
        for k in range(i + 1, i + t["held"] + 1):
            cur = t["pnl_pct"] if k == i + t["held"] else (A["c"][k] / entry - 1) * 100
            if A["t"][k] in ret: ret[A["t"][k]] += 0.10 * (cur - prev) / 100; inv[A["t"][k]] += 0.10
            prev = cur
    expo = statistics.mean(inv.values())
    for nm, ser in (("Q10 sleeve daily", ret), (f"universe at the same {expo:.0%} exposure", {d: expo * statistics.mean(uni[d]) for d in days})):
        eq = peak = 1.0; dd = 0.0
        for d in days: eq *= 1 + ser[d]; peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
        v = [ser[d] for d in days]
        print(f"  {nm}: ret {100 * (eq - 1):.1f}% maxDD {100 * dd:.1f}% sharpe {statistics.mean(v) / statistics.pstdev(v) * 252 ** .5:.2f}")
