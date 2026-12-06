import bot, lab_stale

def _b(day): return [{"t": day + "T05:00:00Z", "c": 1.0}]

def test_stale_symbols_flags_only_dead_histories():
    bars = {"AAA": _b("2026-12-04"), "HOL": _b("2026-11-27"), "SQ": _b("2025-01-17")}
    assert bot.stale_symbols(bars) == ["SQ"]
    assert bot.stale_symbols({"SQ": _b("2025-01-17")}) == []
    assert bot.stale_symbols({"X": [{"c": 1.0}]}) == [] and bot.stale_symbols({}) == []

def test_compare_counts_differences():
    r = lab_stale.compare({"d1": ["A", "B"], "d2": ["A"]}, {"d1": ["B", "A"], "d2": ["A"]})
    assert r["order_diff"] == ["d1"] and r["set_diff"] == [] and r["top_diff"] == [] and r["multi"] == 1
