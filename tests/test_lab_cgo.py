import lab_cgo as C

def test_turnover_averages_to_the_assumed_annual_rate():
    V = C.turnover([100, 300, 200, 200], 1.0)
    assert abs(sum(V) / len(V) - 1.0 / 252) < 1e-12 and V[1] == 3 * V[0]
    assert C.turnover([0, 0], 1.0) == [0.0, 0.0]
    assert max(C.turnover([1] * 99 + [10 ** 9], 2.5)) <= 0.5

def test_overhang_signs_and_weights():
    gain, loss = C.overhang([8.0, 12.0], [0.5, 0.5], 10.0)
    # newest price (12) weighs .5, the older one .5*(1-.5)=.25; normalised 2/3 and 1/3
    assert abs(gain - (1 / 3) * 0.2) < 1e-12 and abs(loss - (2 / 3) * -0.2) < 1e-12
    assert C.overhang([5.0, 6.0], [0.1, 0.1], 10.0)[1] == 0

def test_measures_use_only_earlier_prices_and_need_history():
    A = dict(c=[10.0] * 400, v=[1000] * 400)
    assert C.measures(A, 200) is None
    base = C.measures(A, 350)
    A["c"][351:] = [99.0] * 49; A["v"][351:] = [5] * 49
    assert C.measures(A, 350) == base and base["vnsp"] == 0

def test_vnsp_adds_the_loss_side():
    A = dict(c=[20.0] * 320 + [10.0], v=[1000] * 321)
    m = C.measures(A, 320)
    assert m["gain"] == 0 and abs(m["loss"] + 1.0) < 1e-9 and abs(m["vnsp"] - C.LOSS_W) < 1e-9

def test_upto_drops_months_ending_after_the_year():
    P = {("2025-11-28", "2025-12-31"): 1, ("2025-12-31", "2026-01-30"): 2}
    assert list(C.upto(P, "2025").values()) == [1]
