import lab_wvf as M

def test_wvf_formula():
    c = [100.0] * 21 + [90.0]; l = [100.0] * 21 + [80.0]
    w = M.wvf_series(c, l)
    assert w[20] is None and w[21] == 20.0

def test_spike_uses_only_past_and_flags_a_drop():
    c = [100.0 + (i % 2) * 0.1 for i in range(120)]; l = [x - 0.5 for x in c]; l[100] = 85.0
    S = M.spikes(M.wvf_series(c, l))
    assert S[60] is None and S[100][0] and S[100][1] > 1
    assert M.spikes(M.wvf_series(c[:101], l[:101]))[100] == S[100]

def test_spike_end_is_first_quiet_day():
    S = [None, (False, 0), (True, 2), (False, 0), (False, 0)]
    assert [M.spike_end(S, i) for i in range(5)] == [False, False, False, True, False]
