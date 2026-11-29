import random
import pytest
np = pytest.importorskip("numpy")   # lab-only dependency; the live bot and CI do not install numpy
import mr, sweep
import lab_partialbar as P

def _bars(seed, n=300):
    rng = random.Random(seed); px = 50.0; out = []
    for i in range(n):
        o = px; px *= 1 + rng.gauss(.001, .025)
        out.append({"t": f"d{i:04d}", "o": o, "h": max(o, px) * 1.01, "l": min(o, px) * .99, "c": px, "v": 1000})
    return out

def test_zero_noise_matches_live_indicators():
    bars = _bars(1); A = sweep.build(bars); p = P.prep(A)
    I = P.indicators(p, np.zeros(len(p["idx"])))
    for j in (0, 37, len(p["idx"]) - 1):
        d = bars[:p["idx"][j] + 1]
        assert abs(I["r2"][j] - mr._rsi([b["c"] for b in d])) < 1e-6
        assert abs(I["zreg"][j] - mr.zreg(d, 20)) < 1e-6
        assert abs(I["vol60"][j] - mr.vol60(d)) < 1e-6

def test_perturbed_bar_matches_rebuilt_bar():
    bars = _bars(2); A = sweep.build(bars); p = P.prep(A)
    j = 50; i = int(p["idx"][j]); eps = np.zeros(len(p["idx"])); eps[j] = -.03
    I = P.indicators(p, eps)
    last = dict(bars[i]); last["c"] *= .97; last["l"] = min(last["l"], last["c"])
    B = sweep.build(bars[:i] + [last])
    for key, k in (("r2", "r2"), ("atr", "atr"), ("s20", "s20"), ("s200", "s200"), ("ibs", "ibs"), ("ret3", "ret3")):
        assert abs(I[key][j] - B[k][i]) < 1e-6, key

def test_zero_noise_exit_matches_sweep_sim():
    A = sweep.build(_bars(3))
    for i in range(205, 290, 7):
        a = P.sim_noisy_exit(A, i, A["atr"][i], np.zeros(len(A["c"])))
        b = sweep.sim(A, i, "long", 4.0, "prevhl", 7)
        assert a["te"] == b["te"] and abs(a["pnl_pct"] - b["pnl_pct"]) < 1e-9

def test_cooldown():
    assert P.cooldown([10, 11, 12, 13, 20]) == [10, 13, 20]
