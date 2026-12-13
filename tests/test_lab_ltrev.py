import lab_ltrev as R

def test_past_return_uses_only_the_window_that_ends_a_year_earlier():
    c = [1.0] * 100
    c[10], c[60], c[99] = 2.0, 3.0, 50.0
    assert R.past_return(c, 99, back=89, skip=39) == 0.5      # c[60] / c[10] - 1; later prices are ignored
    assert R.past_return(c, 50, back=89, skip=39) is None

def test_ranks_put_the_biggest_loser_at_zero_and_need_50_stocks():
    days = [f"d{i:04}" for i in range(300)]
    AS = {f"S{k:02}": {"t": days, "c": [100.0] * 40 + [100.0 + k] * 260} for k in range(50)}
    out = R.ranks(AS, [days[-1]], back=299)
    assert out[("S00", days[-1])] == 0.0 and out[("S49", days[-1])] == 1.0
    del AS["S49"]
    assert R.ranks(AS, [days[-1]], back=299) == {}

def test_tilt_sizes_losers_up_and_winners_down():
    T = [dict(p=0.1, pnl_pct=4.0, R=1.0), dict(p=0.5, pnl_pct=4.0, R=1.0), dict(p=0.9, pnl_pct=4.0, R=1.0)]
    assert [t["pnl_pct"] for t in R.tilt(T)] == [5.0, 4.0, 3.0]
