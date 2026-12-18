import lab_lunar as L

def test_known_new_and_full_moons():
    assert L.moon_age("2000-01-06") < 1.0 or L.moon_age("2000-01-06") > L.SYN - 1.0   # new moon
    a = L.moon_age("2024-04-08")                     # total solar eclipse = new moon
    assert a < 1.5 or a > L.SYN - 1.5
    a = L.moon_age("2024-12-15")                     # full moon
    assert abs(a - L.SYN / 2) < 1.5

def test_phase_helpers():
    assert L.near_new(0.5) and L.near_new(L.SYN - 0.5) and not L.near_new(L.SYN / 2)
    assert L.waxing(3.0) and not L.waxing(20.0)
