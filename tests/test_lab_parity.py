import copy, datetime, pathlib
import lab_parity as P
from rules_loader import load_rules


def test_window_is_900_calendar_days_up_to_the_day():
    dates = [(datetime.date(2022, 1, 1) + datetime.timedelta(days=i)).isoformat() for i in range(1200)]
    w = P.window(dates, dates, dates[1000])
    assert w[0] == dates[100] and w[-1] == dates[1000]


def test_weekday_hold_counts_market_holidays():
    plain = ["2026-03-%02d" % d for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13)]
    assert P.weekday_hold(plain, 0) == 7
    holiday = [d for d in plain if d != "2026-03-05"]          # a weekday with no session: live exits one session sooner
    assert P.weekday_hold(holiday, 0) == 6


def _A(highs, opens=None, lows=None, closes=None):
    n = len(highs)
    c = closes or [100.0] * n
    return {"c": c, "h": highs, "o": opens or [100.0] * n, "l": lows or [99.0] * n, "atr": [1.0] * n, "t": [f"d{i:02d}" for i in range(n)]}


def test_take_profit_caps_the_trade_at_8_atr():
    A = _A([101, 120, 101, 101], closes=[100, 119, 100, 100])
    assert P.sim_live(A, 0, take=None)["pnl_pct"] > 18          # backtest: exit at the close above the prior high
    r = P.sim_live(A, 0, take=8.0)
    assert 7.8 < r["pnl_pct"] < 8.0 and r["held"] == 1


def test_stop_beats_take_profit_on_the_same_bar():
    A = _A([101, 120, 101], lows=[99, 90, 99], closes=[100, 95, 100])
    assert P.sim_live(A, 0, take=8.0) == P.sim_live(A, 0, take=None)


def test_replay_runs_the_live_scan_without_side_effects(monkeypatch):
    sig = object()
    monkeypatch.setattr(P.mr, "detect", lambda daily, stop_atr=4.0: type("S", (), {"name": "mr_F", "notes": "x"})() if daily[-1]["c"] < 90 else None)
    monkeypatch.setattr(P.bot, "journal", lambda row: (_ for _ in ()).throw(AssertionError("replay must not journal")))
    rules = copy.deepcopy(load_rules(pathlib.Path(__file__).parent.parent / "rules.yaml"))
    rules["swing"]["mr"].update(vol_min=0, zreg_max=None, tilt=False, breadth_min=0.0)
    day0 = datetime.date(2025, 1, 1)
    def series(last):
        return [{"t": (day0 + datetime.timedelta(days=i)).isoformat(), "o": 100, "h": 101, "l": 99, "c": 100 if i < 249 else last, "v": 1} for i in range(250)]
    bars = {"AAPL": series(80), "MSFT": series(100), "SPY": series(110)}
    dates = {s: [b["t"] for b in v] for s, v in bars.items()}
    engine = P.Replay(rules)
    got = P.scan_day(engine, bars, dates, ["AAPL", "MSFT"], dates["SPY"][-1])
    assert [s for s, _, _ in got] == ["AAPL"]
    bars["SPY"] = series(50)                                     # below its 200-day average: the live gate must block
    assert P.scan_day(engine, bars, dates, ["AAPL", "MSFT"], dates["SPY"][-1]) == []


def test_build_keeps_live_order():
    A = _A([101] * 20); A["ix"] = {d: i for i, d in enumerate(A["t"])}
    A["t"] = [(datetime.date(2025, 1, 6) + datetime.timedelta(days=i)).isoformat() for i in range(20)]
    A["ix"] = {d: i for i, d in enumerate(A["t"])}
    T = P.build({"X": A, "Y": A}, {A["t"][0]: [("Y", 1.5), ("X", 1.5)]})
    assert [t["sym"] for t in sorted(T, key=lambda t: -t["score"])] == ["Y", "X"]
    flat = P.build({"X": A}, {A["t"][0]: [("X", 1.5)]}, tilt=None)[0]
    assert abs(T[1]["pnl_pct"] - 1.5 * flat["pnl_pct"]) < 1e-9
