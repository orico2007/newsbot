import lab_confluence as L

def fake(fired):
    return lambda A, i, kind: any((i, r) in fired for r in kind[5:])

def test_confluence_counts_rules():
    f = fake({(5, "A"), (5, "F")})
    assert L.confluence(None, 5, f) == 2 and L.confluence(None, 4, f) == 0

def test_repeated_looks_only_backwards():
    f = fake({(5, "E"), (6, "A")})
    assert not L.repeated(None, 5, 2, f)          # same bar and later bars do not count
    assert L.repeated(None, 7, 2, f) and not L.repeated(None, 9, 2, f)

def test_resize_clips():
    t = [{"pnl_pct": 2.0, "R": 1.0}]
    assert L.resize(t, [1.5], [True])[0]["pnl_pct"] == 3.0
    assert L.resize(t, [0.5], [False])[0]["pnl_pct"] == 1.0

def test_variants_are_tracked_by_challenger():
    import challenger
    kinds = [v[3] for v in challenger.VARIANTS if len(v) > 3 and isinstance(v[3], str)]
    assert "fresh_only" in kinds and "fresh_tilt" in kinds
