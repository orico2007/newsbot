import lab_annprem as M

def series(n=200, spikes=()):
    c, v = [100.0], [1000.0]
    for i in range(1, n):
        big = i in spikes
        c.append(c[-1] * (1.08 if big else (1.005 if i % 2 else 0.995))); v.append(5000.0 if big else 1000.0)
    return {"c": c, "v": v}

def test_events_need_volume_and_move_and_respect_cooldown():
    assert M.events(series(spikes=(80, 100, 150))) == [80, 150]
    quiet = series(spikes=(80,)); quiet["v"][80] = 1000.0
    assert M.events(quiet) == []

def test_events_are_causal():
    A = series(spikes=(80, 150))
    assert M.events({k: x[:120] for k, x in A.items()}) == [80]

def test_month_helpers():
    assert M.prev_month("2025-01") == "2024-12"
    assert M.prev_month("2025-03", 12) == "2024-03"
    A = {"t": ["2025-01-30", "2025-01-31", "2025-02-03"]}
    assert M.month_ends(A) == {"2025-01": 1}

def test_concentration_skips_the_last_two_months():
    vol = {f"2024-{m:02}": 100 for m in range(1, 13)}
    vol["2024-03"] = 300
    c = M.concentration(vol, {"2024-03"}, "2025-01")
    assert c > 1
    assert M.concentration(vol, {"2024-11"}, "2025-01") is None   # inside the 3-month lag
