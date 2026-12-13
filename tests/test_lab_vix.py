import lab_vix as L

def _series(n=300, spike=None):
    days = [f"d{i:04}" for i in range(n)]
    v = [15.0] * n
    if spike is not None: v[spike] = 30.0
    return days, v

def test_states_use_only_the_past():
    days, v = _series(spike=200)
    c = [100.0 + (i % 3) for i in range(300)]
    a = L.states(list(zip(days, v)), days, c)
    v2, c2 = v[:251] + [90.0] * 49, c[:251] + [500.0] * 49
    b = L.states(list(zip(days, v2)), days, c2)
    for k in L.STATES:
        assert all(a[k].get(d) == b[k].get(d) for d in days[:251])

def test_spike_states_and_warmup():
    days, v = _series(spike=200)
    s = L.states(list(zip(days, v)), days, [100.0] * 300)
    assert s["S"][days[200]] is True and s["S"][days[201]] is False
    assert s["Q"][days[200]] is False and s["Q"][days[199]] is True
    assert s["L20"][days[200]] is True and s["L20"][days[0]] is False
    assert days[L.MIN_HIST - 2] not in s["H"] and days[L.MIN_HIST - 1] in s["H"]

def test_realized_is_zero_on_a_flat_series():
    r = L.realized([100.0] * 30)
    assert r[19] is None and r[20] == 0.0

def test_placebo_gap_is_on_minus_off():
    days = [f"d{i:04}" for i in range(200)]
    series = {d: i < 100 for i, d in enumerate(days)}
    real, p = L.placebo(days, series, [days[10], days[150]], [3.0, 1.0], draws=50)
    assert real == 2.0 and 0 <= p <= 1

def test_load_vix_sorts_and_reads_closes(tmp_path):
    f = tmp_path / "v.csv"
    f.write_text("DATE,OPEN,HIGH,LOW,CLOSE\n1990-01-03,1,1,1,18.19\n1990-01-02,1,1,1,17.24\n")
    assert L.load_vix(str(f)) == [("1990-01-02", 17.24), ("1990-01-03", 18.19)]
