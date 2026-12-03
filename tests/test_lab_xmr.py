import lab_xmr as X, sweep

def _bars(closes):
    return [{"t": f"{1000 + i}-01-01", "o": c, "h": c + 1, "l": c - 1, "c": c, "v": 1000} for i, c in enumerate(closes)]

def test_one_open_trade_per_etf_and_end_date_respected():
    closes = [100 + i * 0.5 for i in range(260)]
    for k in range(230, 236): closes[k] = closes[229] - (k - 229) * 2   # a six-day slide inside an uptrend
    A = sweep.build(_bars(closes))
    T = X.trades({"GLD": A}, kind="r2_10")
    assert T and all(b["t"] >= a["te"] for a, b in zip(T, T[1:]))
    assert X.trades({"GLD": A}, kind="r2_10", end="1230-01-01") == []

def test_slippage_is_restored():
    old = sweep.SLIP
    X.trades({"GLD": sweep.build(_bars([100.0 + i for i in range(220)]))}, slip=0.0)
    assert sweep.SLIP == old

def test_champion_outranks_sleeve_for_slots():
    out = X.combine([{"score": -50}], [{"score": -1}])
    assert out[0]["score"] > out[1]["score"]
