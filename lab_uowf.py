"""Walk-forward check of the run177 challenger (skip signals when SPY Ultimate Oscillator is high). Backtest only.
Run177's cut (55.956) was the top-third boundary of ALL 396 live-like signals, 2024-26 included, so it saw the test years.
Pre-registered here: (a) cut from 2021-23 signals only; (b) expanding cut from earlier signals only (first 60 pass);
(c) top third of SPY's own previous 252 sessions (no signal list needed); (d) fixed neighbours 50/52.5/55/57.5/60."""
import datetime
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_uofi import uo, SPY_UO_CUT

def upper_tercile(vals):
    v = sorted(vals); return v[2 * len(v) // 3]

def expanding_skip(T, val, warmup=60):
    """Keep trades whose value is <= the top-third boundary of signals on strictly earlier dates; keep all during warm-up."""
    out, past, pending, day = [], [], [], None
    for t in sorted(T, key=lambda t: t["t"]):
        d = t["t"][:10]
        if d != day: past += pending; pending, day = [], d
        if len(past) < warmup or val(t) <= upper_tercile(past): out.append(t)
        pending.append(val(t))
    return out

def trailing_cuts(series, n=252):
    """{date: top-third boundary of the n values before that date}; series is [(date, value)] in date order."""
    return {series[i][0]: upper_tercile([v for _, v in series[i - n:i]]) for i in range(n, len(series))}

def variant(AS, ctx):
    """Champion trade list with the expanding (past signals only) cut, tracked by challenger.py."""
    spy = lab.load_bars()["SPY"]
    h, l, c = [b["h"] for b in spy], [b["l"] for b in spy], [b["c"] for b in spy]
    M = {b["t"][:10]: uo(h, l, c, k) for k, b in enumerate(spy)}
    T = [t for t in challenger.live_like(AS, ctx) if M.get(t["t"][:10]) is not None]
    return expanding_skip(T, lambda t: M[t["t"][:10]])

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    h, l, c = [b["h"] for b in spy], [b["l"] for b in spy], [b["c"] for b in spy]
    series = [(b["t"][:10], uo(h, l, c, k)) for k, b in enumerate(spy)]
    series = [(d, v) for d, v in series if v is not None]
    M = dict(series); val = lambda t: M[t["t"][:10]]
    T = [t for t in challenger.live_like(AS, ctx) if t["t"][:10] in M]
    early = upper_tercile([val(t) for t in T if t["t"][:4] <= "2023"])
    TC = trailing_cuts(series)
    V = [("champion", T), (f"run177 cut {SPY_UO_CUT} (saw all years)", [t for t in T if val(t) <= SPY_UO_CUT]),
         (f"(a) cut from 2021-23 only = {early:.2f}", [t for t in T if val(t) <= early]),
         ("(b) expanding cut, past signals only", expanding_skip(T, val)),
         ("(c) SPY's own trailing 252d top third", [t for t in T if t["t"][:10] not in TC or val(t) <= TC[t["t"][:10]]])]
    V += [(f"(d) fixed cut {x}", [t for t in T if val(t) <= x]) for x in (50, 52.5, 55, 57.5, 60)]
    for name, X in V:
        print(f"signals={len(X)}"); row(name, X, kw, cut)
        row("   2024-25 only", [t for t in X if "2024" <= t["t"][:4] <= "2025"], kw, cut)
