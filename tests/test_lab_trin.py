import lab_trin as L

def test_trin_definition():
    # 2 up / 1 down, but the decliner has most of the volume -> well above 1
    assert L.trin([(1, 100), (1, 100), (-1, 800)]) == 8.0
    assert L.trin([(1, 100), (1, 100)]) is None

def test_series_skips_etfs():
    b = lambda c, v: [{"t": "2024-01-01", "c": 10, "v": 1}, {"t": "2024-01-02", "c": c, "v": v}]
    S = L.series({"A": b(11, 100), "B": b(9, 200), "SPY": b(9, 10 ** 9)}, min_n=2)
    assert S == {"2024-01-02": 2.0}

def test_sleeve_exit_and_cost():
    spy = [{"t": f"2024-01-{i+1:02d}", "c": c, "h": c + 1} for i, c in enumerate([100, 100, 99, 103, 103, 103])]
    T = L.sleeve(spy, lambda d: d == "2024-01-02")
    assert len(T) == 1 and T[0][2] == 2 and abs(T[0][1] - 2.9) < 1e-9
