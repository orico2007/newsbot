import lab_cooldown as C, lab_trigabl as T

def _bars(ibs=0.5, r2=50.0):
    return {"c": [100.0], "ibs": [ibs], "r2": [r2]}

def test_fires_simple_triggers():
    assert T.fires(_bars(), 0, "none")
    assert T.fires(_bars(ibs=0.1), 0, "ibs") and not T.fires(_bars(ibs=0.3), 0, "ibs")
    assert T.fires(_bars(r2=9.0), 0, "r2_10") and not T.fires(_bars(r2=10.0), 0, "r2_10")

def test_dedupe_priority_keeps_primary_first():
    p = [{"sym": "A", "t": "d1", "score": 1}]
    e = [{"sym": "A", "t": "d1", "score": 9}, {"sym": "B", "t": "d1", "score": 9}]
    out = T.dedupe_priority(p, e)
    assert [x["sym"] for x in out] == ["A", "B"] and out[0]["score"] > out[1]["score"]
    assert p[0]["score"] == 1

def test_suppressed_is_set_difference():
    a = [{"sym": "A", "t": "d1"}, {"sym": "A", "t": "d2"}]
    assert C.suppressed(a, a[:1]) == a[1:]
