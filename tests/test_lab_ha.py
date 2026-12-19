import lab_ha as L

def test_ha_state_on_falling_series():
    n = 80
    c = [200 - k for k in range(n)]
    A = {"o": [x + 0.5 for x in c], "h": [x + 0.6 for x in c], "l": [x - 0.5 for x in c], "c": c}
    m = L.measures(A, 70)
    assert m["hacolor"] == 1.0 and m["hastreak"] >= 3
    assert L.measures(A, 10) is None
