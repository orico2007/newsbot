from lab_prospect import tk, weigh, block_rets

def test_weights_and_value():
    assert weigh(0, .61) == 0 and weigh(1, .61) == 1
    assert weigh(.01, .61) > .01                       # small probabilities are over-weighted
    assert tk([0.1, -0.1]) < 0                         # loss aversion
    assert tk([-0.01] * 9 + [0.3]) > tk([0.01] * 9 + [-0.3])  # lottery shape beats crash shape

def test_block_rets_market_adjusted_and_no_lookahead():
    c = [100, 110, 121, 999]; m = [100, 100, 110, 999]
    assert [round(x, 4) for x in block_rets(c, m, 2, 1, 2)] == [0.0, 0.1]
    assert block_rets(c, m, 2, 1, 3) is None
    assert block_rets(c, [None] + m[1:], 2, 1, 2) is None
