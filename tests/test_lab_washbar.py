import random
import lab_washbar as W

def T(y, pnl):
    return dict(sym="A", t=f"{y}-03-01", pnl_pct=pnl, R=pnl, days=1)

def test_identical_lists_do_not_pass():
    c = [T("2025", 2), T("2025", -1), T("2026", 2), T("2026", -1)]
    assert not W.passes(c, c, "2026-01-01")["all"]

def test_uniformly_better_passes():
    c = [T("2025", 2), T("2025", -1), T("2026", 2), T("2026", -1)]
    v = [T("2025", 3), T("2025", -1), T("2026", 3), T("2026", -1)]
    assert W.passes(c, v, "2026-01-01")["all"]

def test_resample_keeps_month_count_per_year():
    months = ["2025-01", "2025-02", "2026-01"]
    S = W.resample(months, random.Random(1))
    assert sorted(m[:4] for m, _ in S) == ["2025", "2025", "2026"]
