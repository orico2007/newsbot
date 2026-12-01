import pathlib
import scorecard

def test_rwm_reverse_split_row_is_split_neutral():
    """RWM did a 1-for-2 reverse split while held; the paper account kept the old share count, so the trade was logged as +74%."""
    root = pathlib.Path(__file__).resolve().parent.parent
    rows = [t for t in scorecard.read_trades(root / "data" / "trades.csv") if t["symbol"] == "RWM" and t["closed"].startswith("2026-11-23")]
    assert len(rows) == 1
    assert 3.0 < rows[0]["pnl_pct"] < 4.0 and 1.0 < rows[0]["R"] < 2.0
    assert float(rows[0]["entry"]) == 14.4 and 14.8 < float(rows[0]["exit"]) < 15.0
    assert "reverse split" in rows[0]["reason"]
