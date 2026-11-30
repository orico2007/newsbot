import lab_volprem as V

def test_vclass_top_and_bottom_five_of_fifty():
    ref = list(range(1, 50))                       # 49 reference days, values 1..49
    assert V.vclass(ref + [45.5]) == "H" and V.vclass(ref + [44.5]) == "N"
    assert V.vclass(ref + [4.5]) == "L" and V.vclass(ref + [5.5]) == "N"

def test_features_ignore_later_bars_and_apply_price_floor():
    A = dict(c=[10.0] * 80, v=[100] * 60 + [900] + [100] * 19)
    base = V.features(A, 60)
    assert base["cls"] == "H" and base["vr"] == 9.0 and base["r1"] == 0
    A["c"][61:] = [1.0] * 19; A["v"][61:] = [10 ** 9] * 19
    assert V.features(A, 60) == base
    assert V.features(A, 49) is None and V.features(A, 62) is None

def test_mid_return_is_middle_forty_percent():
    day = [dict(sym=f"S{k}", r1=k) for k in range(10)]
    V.mid_return(day); V.mark_extremes({"d": day})
    assert [x["r1"] for x in day if x["normal"]] == [3, 4, 5, 6]
    assert [x["r1"] for x in day if x["up"]] == [7, 8, 9] and [x["r1"] for x in day if x["down"]] == [0, 1, 2]

def test_recent_window_excludes_signal_day():
    A = dict(c=[10.0] * 120, v=[100] * 100 + [900] + [100] * 19)
    assert V.recent(A, 100, "H", 0, 0) and not V.recent(A, 100, "H", 1, 20)
    assert V.recent(A, 110, "H", 1, 20) and not V.recent(A, 110, "H", 1, 5)

def test_finished_drops_trades_exiting_after_the_year():
    assert V.finished([dict(t_exit="2025-12-31"), dict(t_exit="2026-01-02")], "2025") == [dict(t_exit="2025-12-31")]
