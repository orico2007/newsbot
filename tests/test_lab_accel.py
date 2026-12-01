import math
import lab_accel as L

def test_acceleration_is_recent_return_minus_prior_return():
    c = [100.0, 110.0, 132.0]   # +10% then +20%
    assert abs(L.acceleration(c, 2, half=1) - 0.10) < 1e-12
    assert L.acceleration(c, 1, half=1) is None

def test_curvature_sign_and_no_lookahead():
    convex = [math.exp(1e-5 * k * k) for k in range(300)]
    concave = [math.exp(-1e-5 * k * k) for k in range(300)]
    straight = [math.exp(0.001 * k) for k in range(300)]
    assert L.curvature(convex, 280) > 0 > L.curvature(concave, 280)
    assert abs(L.curvature(straight, 280)) < 1e-9
    assert L.curvature(convex, 251) is None
    changed = convex[:260] + [1.0] * 40          # data after i - skip must not matter
    assert L.curvature(changed, 280) == L.curvature(convex, 280)

def test_convex_winners_filters_momentum_first():
    c = [dict(sym=str(k), mom=k, curv=-k) for k in range(10)]
    c[0]["curv"] = 100                            # very convex loser must not be picked
    got = [t["sym"] for t in L.convex_winners(c, frac=0.4)]
    assert got == ["6", "7"]
