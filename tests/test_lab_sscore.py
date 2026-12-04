import numpy as np
import lab_sscore as L

def test_fit_recovers_beta_and_flags_a_drop_below_equilibrium():
    rng = np.random.default_rng(1)
    x = rng.normal(0, 0.01, 60)
    r = 1.5 * x + rng.normal(0, 0.002, 60)
    r[-5:] -= 0.012
    beta, b, m, seq = L.fit(r, x)
    assert 1.2 < beta < 1.8
    assert 0 < b < 1 and seq > 0
    assert L.fit(r, np.zeros(60)) is None

def test_hedged_trade_pnl_and_exit_rule():
    d = [f"2021-01-{i:02}" for i in range(4, 8)]
    px = lambda v: [{"t": t, "c": c} for t, c in zip(d, v)]
    raw = {"AAPL": px([100, 101, 104, 104]), "XLK": px([50, 50, 51, 51])}
    S = {"AAPL": {d[0]: (-2.0, 1.0, True), d[1]: (-1.0, 1.0, True), d[2]: (0.0, 1.0, True), d[3]: (0.0, 1.0, True)}}
    T = L.trades(raw, S, "long")
    assert len(T) == 1 and T[0]["t"] == d[0] and T[0]["t_exit"] == d[2]
    assert abs(T[0]["pnl_pct"] - (4 - 2 - 0.2)) < 1e-9   # stock +4%, ETF +2% x beta 1, four 0.05% fills
