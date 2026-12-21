import lab_drought as L

def test_sig_measures_uses_only_earlier():
    sg = [{"t": "2024-01-02", "sym": "A"}, {"t": "2024-01-10", "sym": "A"}, {"t": "2024-01-10", "sym": "B"}, {"t": "2024-03-01", "sym": "A"}]
    m = L.sig_measures(sg)
    assert m[id(sg[0])] is None
    assert m[id(sg[1])]["drought"] == 8 and m[id(sg[1])]["rep90"] == 1
    assert m[id(sg[2])]["since_same"] == 999 and m[id(sg[2])]["recent5"] == 0
    assert m[id(sg[3])]["since_same"] == 51 and m[id(sg[3])]["rep90"] == 2
