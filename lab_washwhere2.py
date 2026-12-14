"""Lab run 218, part 2: how fragile is the 2021-25 pass of the breadth>=15% row (surfaced post hoc by lab_washwhere's
control)? Paired month bootstrap, within year, of the challenger.py bar. The rules change which trades are taken, so each
list is resampled with the same months. 2026 sealed. Diagnostic only."""
import random
import lab, sweep, research, challenger
import portfolio_test as PT
from lab_washbar import passes, resample, share

def paired_bootstrap(champ, var, cut="2025-01-01", draws=3000, seed=218):
    by = lambda T: {m: [t for t in T if t["t"][:7] == m] for m in {t["t"][:7] for t in T}}
    C, V = by(champ), by(var); months = sorted(set(C) | set(V)); rng = random.Random(seed); R = []
    for _ in range(draws):
        S = resample(months, rng)
        R.append(passes([t for m, _ in S for t in C.get(m, [])], [t for m, _ in S for t in V.get(m, [])], cut))
    return share(R)

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    def taken(b):
        T = [t for t in challenger.live_like(AS, ctx, breadth=b) if t["t"][:4] <= "2025"]
        return lab.portfolio(T, **challenger.DEF_PORT)["trades"]
    champ = taken(0.10)
    for b in (0.13, 0.14, 0.15, 0.16, 0.20):
        v = taken(b)
        print(b, "real:", passes(champ, v, "2025-01-01"), "\n     bootstrap:", paired_bootstrap(champ, v), flush=True)
