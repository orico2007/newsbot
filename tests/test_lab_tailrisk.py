"""Lab run 205: Hill tail estimator and no-look-ahead percentile (no price cache needed)."""
import math
import lab_tailrisk as t


def test_hill_is_scale_free_and_needs_a_tail():
    r = [-0.001 * i for i in range(1, 201)] + [0.001 * i for i in range(1, 801)]
    a = t.hill(r, 0.05)
    assert a > 0 and math.isclose(a, t.hill([3 * x for x in r], 0.05))
    assert t.hill(r[:100], 0.05) is None          # fewer than 20 exceedances
    assert t.hill([0.01] * 1000) is None          # no negative threshold


def test_rank_uses_only_earlier_days():
    S = {f"d{i:03d}": float(i) for i in range(100)}
    out = t.rank(S)
    assert "d059" not in out and out["d060"] == 1.0
    S["d099"] = -1.0
    assert t.rank(S)["d060"] == out["d060"] and t.rank(S)["d099"] == 0.0
