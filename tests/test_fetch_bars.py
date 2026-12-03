import gzip, json, pathlib, sys
import market
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_bars

class B:
    def __init__(self, paper=True): pass
    def bars(self, sym, tf, start): return [{"t": "2026-01-02T05:00:00Z", "o": 1, "h": 2, "l": 1, "c": 2, "v": 3}]

def read(p): return json.load(gzip.open(p, "rt", encoding="utf-8"))

def test_cross_asset_etfs_go_to_their_own_file(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    main, cross = tmp_path / "a" / "bars.json.gz", tmp_path / "a" / "cross.json.gz"
    monkeypatch.setattr(fetch_bars, "AlpacaBroker", B)
    monkeypatch.setattr(fetch_bars.time, "sleep", lambda s: None)
    monkeypatch.setattr(sys, "argv", ["x", "--out", str(main), "--cross-out", str(cross)])
    fetch_bars.main()
    assert set(read(cross)) == set(fetch_bars.CROSS)
    assert "SPY" in read(main) and not set(read(main)) & set(fetch_bars.CROSS)

def test_cross_asset_etfs_are_not_in_the_traded_universe(monkeypatch):
    monkeypatch.chdir(ROOT)
    from rules_loader import load_rules
    assert not set(fetch_bars.CROSS) & (set(load_rules()["swing"]["watchlist"]) | set(market.SECTOR_OF))
