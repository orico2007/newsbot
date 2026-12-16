import lab_gapmom as G

def test_ratio_and_signal():
    c = [10] * 7
    o = [10, 12, 9, 12, 9, 12, 9]        # gaps +2 -1 +2 -1 +2 -1
    ratio, sig = G.gap_momentum(o, c, n=2, s=2)
    assert ratio[:2] == [None, None] and ratio[2] == 200
    assert sig[2] is None and sig[3] == 200

def test_no_down_gap_is_unknown():
    ratio, sig = G.gap_momentum([10, 11, 11, 11], [10] * 4, n=2, s=1)
    assert ratio[3] is None and sig[3] is None

def test_state_and_exit_on_turn_down():
    sig = [None, 1, 2, 3, 2]
    assert G.state(sig, 2) == 1 and G.state(sig, 4) == 0 and G.state(sig, 1) is None
    c = [100, 100, 101, 102, 103]
    A = dict(c=c, o=c, l=[x - 1 for x in c], atr=[5] * 5, t=list("abcde"))
    r = G.trade(A, sig, 2)
    assert r["held"] == 2 and r["t_exit"] == "e" and r["pnl_pct"] > 1.8

def test_timing_uses_previous_close_state():
    d = ["2024-01-0%d" % i for i in range(1, 5)]
    r, dd, inn, bh, db = G.timing(d, [100, 100, 110, 121], [1, 2, 3, 2], ("2024",))
    assert abs(r - 20.945) < .01 and round(bh) == 21 and inn == 200 / 3
