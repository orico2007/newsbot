import lab_eseason as E

def test_season_window_edges():
    assert not E.in_season("2024-01-10") and E.in_season("2024-01-11")
    assert E.in_season("2024-02-20") and not E.in_season("2024-02-21")
    assert not E.in_season("2024-03-15") and E.in_season("2024-10-31") and E.in_season("2024-11-01")
    assert not E.in_season("2024-12-15")

def test_offset_moves_window_later():
    assert E.in_season("2024-01-11") and not E.in_season("2024-01-11", offset=1)
    assert E.in_season("2024-02-21", offset=1)

def test_flag_copies_trades():
    T = [{"t": "2024-01-15"}, {"t": "2024-03-15"}]
    assert [t["season"] for t in E.flag(T)] == [True, False] and "season" not in T[0]
