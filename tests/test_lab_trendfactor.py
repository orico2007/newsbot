import random

import lab_trendfactor as T


def test_ma_ratios_uses_only_past_closes():
    c = [1.0, 2.0, 3.0, 4.0, 100.0]
    assert T.ma_ratios(c, 3, (2, 4)) == [3.5 / 4, 2.5 / 4]
    assert T.ma_ratios(c, 2, (4,)) is None


def test_ols_recovers_known_slopes_with_intercept():
    rng = random.Random(1)
    X = [[rng.random(), rng.random()] for _ in range(50)]
    y = [0.7 + 2.0 * a - 3.0 * b for a, b in X]
    got = T.ols_slopes(X, y)
    assert abs(got[0] - 2.0) < 1e-9 and abs(got[1] + 3.0) < 1e-9


def test_expected_is_trailing_mean_with_no_future_estimates():
    coefs = [(f"m{j:02d}", [float(j)]) for j in range(14)]
    E = T.expected(coefs, 12)
    assert list(E) == ["m11", "m12", "m13"]
    assert E["m11"] == [5.5] and E["m13"] == [7.5]


def test_coefficients_ignore_bars_after_each_month_end():
    rng = random.Random(2)
    stocks = [f"s{k}" for k in range(12)]
    days = [f"d{i:03d}" for i in range(60)]
    AS = {}
    for s in stocks:
        c = [100.0]
        for _ in days[1:]:
            c.append(c[-1] * (1 + rng.gauss(0, 0.02)))
        AS[s] = {"c": c}
    IX = {s: {d: i for i, d in enumerate(days)} for s in stocks}
    ends = [days[20], days[30], days[40]]
    before = T.coefficients(AS, IX, stocks, ends, lags=(3, 5), min_n=10)
    for s in stocks:
        AS[s]["c"][41:] = [1.0] * len(AS[s]["c"][41:])
    assert T.coefficients(AS, IX, stocks, ends, lags=(3, 5), min_n=10) == before
    assert [d for d, _ in before] == [days[30], days[40]]
