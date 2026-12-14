"""Lab run 217: "buying weakness" with limit orders on both ends (web idea,
https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 ; unverified, Nasdaq 100). Backtest only, 2026 sealed.
Paper rules: keep the top half of the universe by 63-day ATR%; signal when RSI3 < 10 at the close; next session buy limit 1%
below the signal day's low; then a sell limit 1.75% above the most recent close, moved every night. No stop, no time exit.
Also tried: the same exit on the champion's own entries.
    python3 lab_weakness.py"""
import random, statistics
import lab, sweep, challenger, research
from sweep import SLIP
from lab_washbar import passes

END = "2025-12-31"
KW = challenger.DEF_PORT

def cut(A):
    n = sum(d <= END for d in A["t"])
    return {k: v[:n] for k, v in A.items()}

def atrp63(A):
    c, h, l = A["c"], A["h"], A["l"]
    tr = [0.0] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) / c[i] for i in range(1, len(c))]
    out = [None] * len(c); s = 0.0
    for i, x in enumerate(tr):
        s += x
        if i >= 63: s -= tr[i - 63]; out[i] = s / 63
    return out

def top_half(vals):
    """vals: {sym: {date: value}} -> set of (sym, date) with value in the upper half of that date's cross-section."""
    by = {}
    for s, d in vals.items():
        for t, v in d.items(): by.setdefault(t, []).append((v, s))
    out = set()
    for t, v in by.items():
        v.sort(reverse=True)
        out.update((s, t) for _, s in v[:len(v) // 2])
    return out

def limit_fill(A, j, lim, through=0.0):
    """buy limit resting on bar j: the fill price, or None. through = how far (fraction) price must trade below the limit."""
    if A["o"][j] <= lim: return A["o"][j]
    return lim if A["l"][j] <= lim * (1 - through) else None

def exit_target(A, j0, entry, target, stop=None, hold=None, through=0.0, stop_from=None):
    """From bar j0+1 a sell limit rests at close[j-1]*(1+target). A stop (if any) is checked first, from stop_from.
    Returns (price, bar index, closed). An unfinished trade is marked at the last close, never dropped."""
    c, h, l, o = A["c"], A["h"], A["l"], A["o"]; n = len(c)
    stop_from = j0 + 1 if stop_from is None else stop_from
    last = n - 1 if hold is None else min(n - 1, j0 + hold)
    for j in range(stop_from, last + 1):
        if stop is not None:
            if j > j0 and o[j] <= stop: return o[j], j, True
            if l[j] <= stop: return stop, j, True
        if j > j0:
            lim = c[j - 1] * (1 + target)
            if o[j] >= lim: return o[j], j, True
            if h[j] >= lim * (1 + through): return lim, j, True
    return c[last], last, hold is not None and last == j0 + hold

def trade(sym, A, j0, fill, px, jx, closed, risk, score):
    entry = fill * (1 + SLIP / 100); pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
    return {"sym": sym, "t": A["t"][j0], "t_exit": A["t"][jx], "pnl_pct": pnl, "R": pnl / risk, "side": "long",
            "score": score, "held": jx - j0, "closed": closed}

def sleeve(AS, elig, r3, gate=None, stop_k=None, hold=None, off=0.01, target=0.0175, through=0.0, atrp=None):
    """one candidate per signal day whose limit fills next day; the portfolio drops names already held."""
    out, sig = [], 0
    for sym, A in AS.items():
        for i in range(210, len(A["c"]) - 1):
            d = A["t"][i]
            if r3[sym][i] is None or r3[sym][i] >= 10 or (sym, d) not in elig: continue
            if gate is not None and not gate.get(d, False): continue
            sig += 1; j = i + 1
            fill = limit_fill(A, j, A["l"][i] * (1 - off), through)
            if fill is None: continue
            stop = fill - stop_k * A["atr"][i] if stop_k else None
            # entry day: the stop can only trigger after the fill (same bar, conservative)
            px, jx, closed = exit_target(A, j, fill, target, stop, hold, through, stop_from=j if stop else None)
            out.append(dict(trade(sym, A, j, fill, px, jx, closed, 10.0, atrp[sym][i]), fill=fill))
    return out, sig

def exit_swap(AS, champ, raw, target, hold=7, stop_k=4.0):
    """the champion's trades (same entries, same size multiple) with the nightly sell limit instead of 'close > prior high'."""
    out = []
    for t, b in zip(champ, raw):
        A = AS[t["sym"]]; i = A["t"].index(b["t"])
        stop = A["c"][i] * (1 + SLIP / 100) - stop_k * A["atr"][i]
        px, jx, _ = exit_target(A, i, A["c"][i], target, stop, hold)
        entry = A["c"][i] * (1 + SLIP / 100); pnl = (px * (1 - SLIP / 100) - entry) / entry * 100
        mult = t["pnl_pct"] / b["pnl_pct"] if b["pnl_pct"] else 1.0
        u = dict(t, pnl_pct=pnl * mult, t_exit=A["t"][jx], held=jx - i)
        u["R"] = u["pnl_pct"] / 10
        out.append(u)
    return out

def marked(AS, taken):
    """daily-marked return and drawdown; positions are marked from their real fill, not the entry day's close."""
    px = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = sorted({d for A in AS.values() for d in A["t"]})
    ent = {}
    for t in taken: ent.setdefault(t["t"], []).append(t)
    cash, open_, last, peak, mdd, eq = 100.0, [], {}, 100.0, 0.0, 100.0
    for d in days:
        for p in open_: last[p["sym"]] = px[p["sym"]].get(d, last[p["sym"]])
        new = []
        for t in ent.get(d, []):
            stake = t.get("size", 0.10) * eq; cash -= stake; last[t["sym"]] = px[t["sym"]][d]
            new.append(dict(t, stake=stake, base=t.get("fill") or px[t["sym"]][d]))
        keep = []
        for p in open_ + new:
            if d >= p["t_exit"] and p.get("closed", True): cash += p["stake"] * (1 + p["pnl_pct"] / 100)
            else: keep.append(p)
        open_ = keep
        eq = cash + sum(p["stake"] * last[p["sym"]] / p["base"] for p in open_)
        peak = max(peak, eq); mdd = max(mdd, (peak - eq) / peak * 100)
    return round(eq - 100, 1), round(mdd, 1)

def span(T, a, b): return [t for t in T if a <= t["t"][:4] <= b]

def row(AS, name, T, last12="2025"):
    P = lab.portfolio(T, **KW); tt = P["trades"]
    ys = {y: research.stat(span(tt, y, y))["pf_pct"] for y in sorted({t["t"][:4] for t in tt})}
    l = research.stat(span(tt, last12, "2025"))
    early, late = (research.stat(span(tt, a, b))["pf_pct"] for a, b in (("2021", "2023"), ("2024", "2025")))
    held = sorted(t.get("held", 0) for t in tt)
    mr, md = marked(AS, tt)
    print(f"{name:44} n={P['n']:4} win={P['win']:5} PF={P['pf_pct']:5} ret={P['ret_pct']:6} dd={P['mdd']:4} | mtm {mr:6}/{md:5} "
          f"| 2025 n={l['n']} PF={l['pf_pct']} | early {early} late {late} | held med {held[len(held)//2]} max {held[-1]} "
          f"worst {min(t['pnl_pct'] for t in tt):.0f}% | {ys}", flush=True)
    return P, ys, {"pf": P["pf_pct"], "ret": P["ret_pct"], "last": l["pf_pct"], "years": ys}

def main():
    full, ctx = sweep.load_all()
    AS = {s: cut(A) for s, A in full.items()}
    atrp = {s: atrp63(A) for s, A in AS.items()}
    r3 = {s: sweep.rsi_wilder(A["c"], 3) for s, A in AS.items()}
    elig = top_half({s: {A["t"][i]: atrp[s][i] for i in range(len(A["c"])) if atrp[s][i] is not None} for s, A in AS.items()})
    gate = ctx["a200"]
    kw = dict(atrp=atrp)

    champ = [t for t in challenger.live_like(full, ctx) if t["t"] <= END]
    raw = [t for t in challenger.live_like(full, ctx, tilt=False) if t["t"] <= END]
    assert [(t["sym"], t["t"]) for t in champ] == [(t["sym"], t["t"]) for t in raw]
    res = {}
    print("== champion and the exit swap (same entries)")
    Pc, _, _ = row(AS, "champion (exit: close > prior high)", champ)
    for tg in (0.01, 0.0175, 0.03):
        T = exit_swap(AS, champ, raw, tg)
        T = [dict(t, closed=True) for t in T]
        res[tg] = row(AS, f"champion entries, sell limit +{tg*100:g}% over close", T)[0]["trades"]

    print("\n== the sleeve")
    sl = {}
    for name, a in (("A paper: no gate, no stop, no time exit", {}),
                    ("B paper + SPY>200d gate", dict(gate=gate)),
                    ("C paper + gate + stop 4 ATR + 7 days", dict(gate=gate, stop_k=4.0, hold=7))):
        T, sig = sleeve(AS, elig, r3, **a, **kw)
        print(f"  signals {sig} fills {len(T)} ({100*len(T)/sig:.0f}%), open at end {sum(not t['closed'] for t in T)}")
        sl[name[0]] = T
        row(AS, name, T)
    print("\n== controls (not for selection)")
    for name, a in (("C with 0.1% trade-through on both limits", dict(gate=gate, stop_k=4.0, hold=7, through=0.001)),
                    ("C entry at signal low (no extra 1%)", dict(gate=gate, stop_k=4.0, hold=7, off=0.0))):
        T, sig = sleeve(AS, elig, r3, **a, **kw); row(AS, name, T)
    rnd_rows = []
    for seed in range(20):
        rnd = random.Random(seed)
        P = lab.portfolio([dict(t, score=rnd.random()) for t in sl["C"]], **KW); rnd_rows.append((P["pf_pct"], P["ret_pct"]))
    print("  C, random ranking, median of 20: PF %.2f ret %.1f" % tuple(statistics.median(x[j] for x in rnd_rows) for j in (0, 1)))

    early = {k: research.stat(span(lab.portfolio(v, **KW)["trades"], "2021", "2023"))["pf_pct"] for k, v in sl.items()}
    pick = max(early, key=early.get)
    print("\n== combined with the champion; sleeve picked on 2021-23 PF:", pick, early)
    C = sl[pick]
    row(AS, "champion + sleeve, shared 12 slots (champ first)", champ + [dict(t, score=t["score"] - 1000) for t in C])
    Ps = lab.portfolio(C, **KW)["trades"]; Pt = Pc["trades"]
    for sz in (0.025, 0.05):
        r = marked(AS, Pt + [dict(t, size=sz) for t in Ps])
        print(f"champion 10% + sleeve own slots {sz*100:g}% per trade: mtm ret/dd {r}")
    mon = lambda X, w: {m: sum(t["pnl_pct"] * w for t in X if t["t_exit"][:7] == m) for m in
                        [f"{y}-{mm:02}" for y in range(2021, 2026) for mm in range(1, 13)]}
    print("monthly P&L correlation:", round(statistics.correlation(list(mon(Pt, .1).values()), list(mon(Ps, .1).values())), 2))
    print("\nexit swap vs champion, promotion bar:", {tg: passes(Pt, v, "2025-01-01") for tg, v in res.items()})

if __name__ == "__main__":
    main()
