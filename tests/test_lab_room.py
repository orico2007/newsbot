import lab_room as L

def test_room():
    assert L.room(11.0, 10.0, 2.0) == 0.5
    assert L.room(10.0, 10.0, 2.0) == 0.0
    assert L.room(11.0, 10.0, 0) is None and L.room(11.0, 10.0, None) is None
