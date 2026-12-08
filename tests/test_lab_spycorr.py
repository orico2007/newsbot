import pytest
from lab_spycorr import pearson, corr_spy

def test_pearson_basic():
    assert pearson([1, 2, 3, 4], [2, 4, 6, 8]) == pytest.approx(1.0)
    assert pearson([1, 2, 3, 4], [8, 6, 4, 2]) == pytest.approx(-1.0)
    assert pearson([1, 1, 1], [1, 2, 3]) is None

def _series(rets, start=100.0):
    c = [start]
    for r in rets: c.append(c[-1] * (1 + r))
    return c

def test_corr_spy_excludes_signal_day_and_aligns_dates():
    rs = [0.01, -0.02, 0.015, -0.005, 0.02, -0.01] * 5  # 30 returns
    sc = _series(rs); dates = [f"2024-01-{k+1:02d}" if k < 31 else f"2024-02-{k-30:02d}" for k in range(len(sc) + 1)]
    A = {"t": [d + "T00:00:00Z" for d in dates], "c": sc + [sc[-1] * 0.5]}  # huge drop on signal bar
    SP = {d: v for d, v in zip(dates, sc)}
    i = len(A["c"]) - 1
    assert corr_spy(A, i, SP, 20) == pytest.approx(1.0)  # signal-day crash not included
    Ainv = dict(A, c=_series([-r for r in rs]) + [1.0])
    assert corr_spy(Ainv, i, SP, 20) == pytest.approx(-1.0)
    assert corr_spy(A, 5, SP, 20) is None
