from sweep import SLIP, sim as ref_sim
from lab_limitexit import sim, scaled

def bars(rows):
    o, h, l, c = zip(*rows)
    return {"o": list(o), "h": list(h), "l": list(l), "c": list(c), "t": [f"2025-01-{k+1:02d}" for k in range(len(c))],
            "atr": [1.0] * len(c)}

def px(r, entry=100.0):
    return round((r["pnl_pct"] / 100 + 1) * entry * (1 + SLIP / 100) / (1 - SLIP / 100), 4)

UP = bars([(101, 102, 99, 100), (100, 103, 99, 101), (101, 104, 100, 103.5), (103, 103, 98, 99), (99, 100, 97, 98)])

def test_reference_matches_sweep():
    assert sim(UP, 0)["pnl_pct"] == ref_sim(UP, 0, "long", 4.0, "prevhl", 7)["pnl_pct"]

def test_limit_fills_at_prior_high_intraday():
    r = sim(UP, 0, "limit")
    assert r["jx"] == 1 and px(r) == 102

def test_limit_gap_up_fills_at_open():
    A = bars([(101, 102, 99, 100), (105, 106, 104, 105), (105, 105, 104, 104)])
    assert px(sim(A, 0, "limit")) == 105

def test_limit_needs_trade_through_when_asked():
    A = bars([(101, 102, 99, 100), (100, 102, 99, 101), (101, 101, 100, 100)])
    assert sim(A, 0, "limit")["jx"] == 1
    assert sim(A, 0, "limit", through=0.001)["jx"] == 2

def test_stop_wins_when_bar_touches_both():
    A = bars([(101, 102, 99, 100), (100, 103, 95, 101), (101, 101, 100, 100)])
    assert px(sim(A, 0, "limit")) == round(100 * (1 + SLIP / 100) - 4, 4)

def test_scaled_averages_both_halves():
    first, both = sim(UP, 0), scaled(UP, 0, "trail")
    second = (99 * (1 - SLIP / 100) / (100 * (1 + SLIP / 100)) - 1) * 100
    assert first["jx"] == 2 and both["jx"] == 3
    assert abs(both["pnl_pct"] - (first["pnl_pct"] + second) / 2) < 1e-9
