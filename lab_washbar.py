"""Lab run 216: how hard is the promotion bar for the washout-age size rule (run 187) to pass by luck, and how fragile is its pass?
Diagnostic only: the rule is frozen, nothing is searched or selected. (1) placebo: shuffle the age>=2 flag over entry days and count
how often a random flag passes the whole challenger.py bar; (2) month-block bootstrap (within year) of the real flag."""
import datetime, random
import lab, sweep, research, challenger
import portfolio_test as PT

def passes(champ, var, cut):
    """The challenger.py PROMOTE-CANDIDATE rule, applied to two lists of taken trades."""
    a, b = research.stat(champ), research.stat(var)
    l = lambda T: research.stat([t for t in T if t["t"] >= cut])["pf_pct"] or 0
    ys = sorted({t["t"][:4] for t in champ} - {"2022"})
    y = lambda T, k: research.stat([t for t in T if t["t"][:4] == k])["pf_pct"]
    py = [(y(champ, k), y(var, k)) for k in ys]
    py = [(c, v) for c, v in py if v is not None]
    ret = lambda T: sum(t["pnl_pct"] for t in T)
    c = dict(pf=(b["pf_pct"] or 0) > (a["pf_pct"] or 0) * 1.03, ret=ret(var) > ret(champ), l12=l(var) > l(champ),
             years=sum(v > c_ for c_, v in py) >= len(py) - 1)
    c["all"] = all(c.values())
    return c

def resample(months, rng):
    """Draw whole months with replacement inside each year; returns [(month key, copy number)]."""
    by = {}
    for m in months: by.setdefault(m[:4], []).append(m)
    return [(rng.choice(v), i) for v in by.values() for i in range(len(v))]

def share(results):
    return {k: round(sum(r[k] for r in results) / len(results), 3) for k in results[0]}

if __name__ == "__main__":
    import lab_washage2 as W
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    last = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    ALL = W.trades(AS, ctx)
    champ = lab.portfolio(ALL, **challenger.DEF_PORT)["trades"]
    var = lab.portfolio(W.tilted(ALL, lambda t: t["age"] >= 2), **challenger.DEF_PORT)["trades"]
    key = lambda t: (t["sym"], t["t"])
    assert [key(t) for t in champ] == [key(t) for t in var], "a size rule must not change which trades are taken"
    print("data through", last, "taken trades", len(champ), "real rule:", passes(champ, var, cut))
    days = sorted({t["t"] for t in champ}); on = {t["t"]: t["age"] >= 2 for t in ALL}
    flags = [on[d] for d in days]; rng = random.Random(216); R = []
    print("entry days", len(days), "share flagged", round(sum(flags) / len(flags), 2))
    for _ in range(3000):
        rng.shuffle(flags); M = dict(zip(days, flags))
        X = [dict(c, pnl_pct=W.clip_tilt(c["pnl_pct"], c["_flat"], M[c["t"]])) for c in champ]
        R.append(passes(champ, X, cut))
    print("random flag passes:", share(R))
    months = sorted({t["t"][:7] for t in champ}); R = []; rng = random.Random(216)
    Cm, Vm = {}, {}
    for c, v in zip(champ, var):
        Cm.setdefault(c["t"][:7], []).append(c); Vm.setdefault(v["t"][:7], []).append(v)
    for _ in range(3000):
        S = resample(months, rng)
        R.append(passes([t for m, _ in S for t in Cm[m]], [t for m, _ in S for t in Vm[m]], cut))
    print("bootstrap of real rule:", share(R))
