import lab_precycle as E

def test_cycle_years():
    assert E.cyc("1993-03-01") == 1 and E.cyc("2022-05-01") == 2 and E.cyc("2024-01-02") == 4 and E.cyc("2021-12-31") == 1

def test_flag_and_shift():
    assert E.in_season("2022-06-01") and not E.in_season("2023-06-01")
    assert E.in_season("2023-06-01", offset=1)

def test_flag_copies_trades():
    T = [{"t": "2022-01-15"}, {"t": "2023-03-15"}]
    assert [t["season"] for t in E.flag(T)] == [True, False] and "season" not in T[0]
