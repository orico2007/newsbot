import lab_washwhere as W
from lab_washwhere2 import paired_bootstrap

def stock(sd, rsi, n=64):
    """flat-drift series whose daily returns alternate +-sd (in %), with a fixed RSI2 on every bar."""
    c = [100.0]
    for i in range(n - 1): c.append(c[-1] * (1 + (sd if i % 2 else -sd) / 100))
    return dict(c=c, t=[f"d{i:03d}" for i in range(n)], r2=[rsi] * n)

def test_split_breadth_counts_volatile_and_calm_names_apart():
    AS = {"v1": stock(3.0, 5), "v2": stock(3.0, 50), "c1": stock(0.5, 5), "c2": stock(0.5, 5)}
    out = W.split_breadth(AS, min_n=2)
    assert out["d063"] == (0.5, 1.0)
    assert "d060" not in out          # vol60 needs 61 bars of history
    assert W.split_breadth(AS, min_n=3) == {}

def test_paired_bootstrap_identical_lists_never_beat_the_champion():
    T = [dict(t=f"2023-{m:02d}-03", pnl_pct=p, R=p) for m in (1, 2, 3) for p in (2.0, -1.0)]
    r = paired_bootstrap(T, T, draws=20)
    assert r["pf"] == 0 and r["ret"] == 0 and r["all"] == 0
