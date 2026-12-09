"""Lab run 178 (2026-12-09): is run 177's SPY Ultimate-Oscillator skip just 'SPY is extended'? Overlap / incremental test (own idea, follow-up).
Pre-registered: 5 SPY state features at the signal date (UO 7/14/28, RSI14, close/SMA20-1, 50d range position, 20d return); for each, skip the
upper tercile of the 396 live-like signals. Report PF/ret/L12/PF per year, overlap (Jaccard) of skipped sets with UO's, and the incremental
test: among trades NOT skipped by feature X, does skipping UO-high still help (and the reverse). 5 skip variants + 4 incremental = 9 looks. Backtest only."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_uofi import uo
import portfolio_test as PT

def rsi(c, n=14):
    out = [None] * len(c); g = l = 0.0
    for k in range(1, len(c)):
        d = c[k] - c[k - 1]; u, dn = max(d, 0), max(-d, 0)
        if k <= n:
            g += u / n; l += dn / n
        else:
            g = (g * (n - 1) + u) / n; l = (l * (n - 1) + dn) / n
        if k >= n: out[k] = 100 - 100 / (1 + g / l) if l > 0 else 100
    return out

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    h, l_, c = [b["h"] for b in spy], [b["l"] for b in spy], [b["c"] for b in spy]
    R = rsi(c)
    F = {}
    for k, b in enumerate(spy):
        if k < 60: continue
        F[b["t"][:10]] = dict(uo=uo(h, l_, c, k), rsi=R[k], ext=c[k] / (sum(c[k-19:k+1]) / 20) - 1,
                              rng=(c[k] - min(l_[k-49:k+1])) / (max(h[k-49:k+1]) - min(l_[k-49:k+1])), r20=c[k] / c[k-20] - 1)
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2
    T = [t for t in challenger.live_like(AS, ctx) if t["t"][:10] in F and F[t["t"][:10]]["uo"] is not None]
    for t in T: t["_f"] = F[t["t"][:10]]
    row("CHAMPION (tilted)", T, kw, cut)
    Q = {}
    for k in ("uo", "rsi", "ext", "rng", "r20"):
        v = sorted(t["_f"][k] for t in T); Q[k] = v[2 * len(v) // 3]
        row(f"skip high {k} (>{Q[k]:.3f})", [t for t in T if t["_f"][k] <= Q[k]], kw, cut)
    hi = lambda k: (lambda t: t["_f"][k] > Q[k])
    U = {id(t) for t in T if hi("uo")(t)}
    for k in ("rsi", "ext", "rng", "r20"):
        S = {id(t) for t in T if hi(k)(t)}
        print(f"overlap skipped sets uo vs {k}: jaccard {len(U & S) / len(U | S):.2f}  (|uo|={len(U)}, |{k}|={len(S)})")
        row(f"  incremental: not-hi {k}, also skip hi uo", [t for t in T if not hi(k)(t) and not hi("uo")(t)], kw, cut)
        row(f"  ref: not-hi {k} only", [t for t in T if not hi(k)(t)], kw, cut)
        row(f"  uo-hi but not-hi {k} (the trades UO alone removes)", [t for t in T if hi("uo")(t) and not hi(k)(t)], kw, cut)
    print("looks: 5 skip + 4 incremental = 9 (run178)")
