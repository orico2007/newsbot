from lab_stmom import month_ends, abn_volume, pick


def test_month_ends_drops_possibly_partial_last_month():
    d = ["2026-01-02", "2026-01-30", "2026-02-27", "2026-03-02"]
    assert month_ends(d) == ["2026-01-30", "2026-02-27"]


def test_abn_volume_uses_only_past_bars_and_excludes_formation_from_base():
    v = [100] * 252 + [200] * 21
    assert abn_volume(v, 272) == 2.0
    assert abn_volume(v + [10 ** 9], 272) == 2.0   # a later bar changes nothing
    assert abn_volume(v, 271) is None              # not enough history


def test_pick_conditional_sort():
    c = [{"ret": r / 100, "av": a} for r, a in zip(range(10), [9, 8, 7, 6, 5, 4, 3, 2, 1, 2])]
    assert [x["ret"] for x in pick(c)] == [0.09]                       # top quintile is ret .09/.08, higher volume of the two
    assert [x["ret"] for x in pick(c, vol_side="low")] == [0.08]
    assert len(pick(c, vol_side=None)) == 2
    assert {x["ret"] for x in pick(c, tail="loser", vol_side=None)} == {0.0, 0.01}
    assert pick([]) == []
