import copy
import mr, bot
from helpers import R, bar
from test_v3_engine import NOW

def uptrend_pullback():
    c = [50 + 0.4 * i for i in range(240)]
    c += [c[-1] * 0.99, c[-1] * 0.98, c[-1] * 0.97]       # 3 sharp down days in an uptrend
    d = [bar(x, 2_000_000, spread=x * 0.004) for x in c]
    d[-1]["h"] = d[-1]["c"] * 1.01; d[-1]["l"] = d[-1]["c"] * 0.998    # close near the low (IBS ~ 0.17)
    return d

def test_detects_rule_a_in_uptrend_pullback():
    s = mr.detect(uptrend_pullback())
    assert s and s.name == "mr_A" and s.side == "long" and s.stop < s.price < s.target

def test_no_signal_in_downtrend_or_without_pullback():
    up = [bar(50 + 0.15 * i, 2_000_000, spread=0.3) for i in range(245)]
    assert mr.detect(up) is None
    down = [bar(150 - 0.15 * i, 2_000_000, spread=0.3) for i in range(245)]
    assert mr.detect(down) is None

def test_exit_rule_prior_day_high():
    d = [bar(10), bar(10)]; d[-2]["h"] = 10.5
    d[-1]["c"] = 10.6; assert mr.exit_now(d)
    d[-1]["c"] = 10.4; assert not mr.exit_now(d)

def test_rules_enabled_and_long_only():
    assert R["swing"]["mr"]["enabled"] and R["swing"]["mr"]["hold_days"] == 7

from test_v3_engine import mk3  # noqa: F401
import pytest

@pytest.fixture(autouse=True)
def _calm_stocks_allowed():
    """The synthetic fixtures are calm stocks; the volatility filter has its own tests below."""
    old = R["swing"]["mr"].get("vol_min", 0); R["swing"]["mr"]["vol_min"] = 0
    oz = R["swing"]["mr"].pop("zreg_max", None); ot = R["swing"]["mr"].pop("tilt", None)
    yield
    if ot is not None: R["swing"]["mr"]["tilt"] = ot
    R["swing"]["mr"]["vol_min"] = old
    if oz is not None: R["swing"]["mr"]["zreg_max"] = oz

def _setup(b, e):
    d = uptrend_pullback(); b.bar_data[("AAA", "1Day")] = d; b.snap["AAA"] = (d[-1]["c"], d[-2]["c"], 2e8)

def test_engine_enters_only_in_bull_regime(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bear"; e.mkt.spy_above200 = False
    assert e._mr_scan(NOW) == 0 and not b.orders
    e.mkt.regime = "neutral"; e.mkt.spy_above200 = True
    assert e._mr_scan(NOW) == 1 and b.orders[0][2] == "buy"
    assert e.state["meta"]["AAA"]["pattern"] == "mr_A"

def test_engine_exits_above_prior_high(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True; e._mr_scan(NOW)
    b._pos = [{"symbol": "AAA", "qty": "10", "current_price": "1", "avg_entry_price": "1", "market_value": "10"}]
    d = b.bar_data[("AAA", "1Day")]; d[-1] = dict(d[-1], c=d[-2]["h"] * 1.01, h=d[-2]["h"] * 1.02)
    e.state["swing_done"] = None; e.swing_pass(NOW, 10)
    assert "AAA" in b.closed

def test_rule_f_fires_without_ibs_condition():
    d = uptrend_pullback(); d[-1]["l"] = d[-1]["c"] * 0.9; d[-1]["h"] = d[-1]["c"] * 1.01     # close near the high: A (IBS) fails
    s = mr.detect(d)
    assert s and s.name in ("mr_F", "mr_E")

def test_mr_position_size_is_10_pct(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True; e._mr_scan(NOW)
    qty, px = b.orders[0][1], b.snap["AAA"][0]
    assert abs(qty * px / 100000 - 0.10) < 0.02

from helpers import FakeBrain, news as _news

def test_bearish_news_vetoes_dip(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    e.brain = FakeBrain(8, "bearish", "swing"); b._news = [_news("1", ("AAA",), 600, "Company slashes guidance")]
    assert e._mr_scan(NOW) == 0 and not b.orders

def test_neutral_or_no_news_allows_dip(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    b._news = [_news("1", ("AAA",), 600, "Company holds conference")]
    assert e._mr_scan(NOW) == 1

def test_shrinking_revenue_vetoes_dip(mk3):
    class F:
        def get(self, s): return {"rev_yoy": -5, "eps_positive": True}
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True; e.funds = F()
    assert e._mr_scan(NOW) == 0

def test_pattern_scan_blocked_by_bearish_news(mk3):
    from test_v3_engine import _flag_setup
    b, e = mk3(); _flag_setup(b)
    e.brain = FakeBrain(8, "bearish", "swing"); b._news = [_news("1", ("AAA",), 600, "Company slashes guidance")]
    e.swing_pass(NOW, 10)
    assert not b.orders

def test_new_entry_logs_previous_trade_in_same_symbol(mk3):
    import csv, bot as _bot
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    e.state["meta"]["AAA"] = {"strategy": "swing", "side": "long", "entry_date": "2026-11-03", "ts": 1.0, "entry": 100.0, "fill": 100.0, "qty": 5, "qty0": 5,
                              "stop0": 95.0, "pattern": "old", "last": 103.0}
    b.fills = {"AAA": 104.0}
    e._mr_scan(NOW)
    rows = list(csv.DictReader(open(_bot.DATA / "trades.csv")))
    assert rows and rows[-1]["symbol"] == "AAA" and rows[-1]["pattern"] == "old" and float(rows[-1]["pnl_pct"]) > 0
    assert e.state["meta"]["AAA"]["pattern"] == "mr_A"

def test_report_reads_journal_with_old_short_header(tmp_path):
    import report
    p = tmp_path / "journal.csv"
    p.write_text("time,symbol,headline,score,direction,reason,action,detail\n" + "2026-11-04T20:00:00+00:00,XOM,h,,,,,,,ENTER,buy,\n", encoding="utf-8")
    assert [r["action"] for r in report.read_journal(p, "2026-11-04")] == ["ENTER"]

def test_mr_scans_sector_constituents_beyond_watchlist(mk3):
    import market
    sym = next(x for x in market.SECTOR_OF if x.isalpha())
    b, e = mk3(); e.r["swing"]["watchlist"] = ["ZZZ"]
    d = uptrend_pullback(); b.bar_data[(sym, "1Day")] = d; b.snap[sym] = (d[-1]["c"], d[-2]["c"], 2e8)
    e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    assert e._mr_scan(NOW) == 1 and b.orders[0][0] == sym

def test_pattern_trades_are_smaller_than_mr_trades(mk3):
    from test_v3_engine import _flag_setup
    b, e = mk3(); _flag_setup(b); e.swing_pass(NOW, 10)
    qty_pattern = b.orders[0][1] * b.snap["AAA"][0] / 100000
    assert qty_pattern < 0.05          # half of a ~4-6% pattern position

def _calm(n=240):
    return [bar(50 + 0.1 * i, 2_000_000, spread=0.3) for i in range(n)]

def test_breadth_filter_blocks_lone_dip(mk3):
    b, e = mk3(); e.r["swing"]["watchlist"] = ["AAA"] + [f"N{i}" for i in range(40)]
    _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    for i in range(40): b.bar_data[(f"N{i}", "1Day")] = _calm()
    assert e._mr_scan(NOW) == 0 and not b.orders             # 1 of 41 stocks oversold = 2% < 10%

def test_breadth_filter_allows_market_wide_washout(mk3):
    b, e = mk3(); e.r["swing"]["watchlist"] = ["AAA"] + [f"N{i}" for i in range(9)]
    _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    for i in range(9): b.bar_data[(f"N{i}", "1Day")] = _calm()
    # fewer than 30 stocks known -> filter cannot judge breadth, so it stays out of the way
    assert e._mr_scan(NOW) == 1

def test_weakest_sector_ranked_first(mk3, monkeypatch):
    import market
    secs = {}
    for sym, sec in market.SECTOR_OF.items():
        if sym.isalpha(): secs.setdefault(sec, []).append(sym)
    (s1, l1), (s2, l2) = [(k, v) for k, v in secs.items() if len(v) >= 3][:2]
    X, Y = l1[0], l2[0]
    b, e = mk3(); e.r["swing"]["watchlist"] = []; e.r["swing"]["mr"]["new_per_day"] = 1
    e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    def bars_for(chg):                                  # last 3 days move by chg
        d = _calm(); last = d[-4]["c"]
        for k, f in zip((-3, -2, -1), (1, 1, 1)): d[k] = bar(last * (1 + chg * (4 + k)), 2_000_000, spread=0.3)
        return d
    sig_ids = {}
    for sym in l1 + l2:
        weak = sym in l1
        d = bars_for(-0.02 if weak else 0.02); b.bar_data[(sym, "1Day")] = d; b.snap[sym] = (d[-1]["c"], d[-2]["c"], 2e8)
    from patterns import Signal
    monkeypatch.setattr(bot.mr, "detect", lambda daily, stop=4.0: Signal("mr_A", "long", "swing", daily[-1]["c"], daily[-1]["c"] * 0.9, daily[-1]["c"] * 1.2) if daily[-1]["c"] and (daily is b.bar_data[(X, "1Day")] or daily is b.bar_data[(Y, "1Day")]) else None)
    assert e._mr_scan(NOW) == 1
    assert b.orders[0][0] == X                          # X's sector fell, Y's sector rose: weakest sector first


def test_vol60_measures_daily_return_stdev():
    assert mr.vol60(uptrend_pullback()) < 1.0
    c = [100.0]
    for i in range(80): c.append(c[-1] * (1.03 if i % 2 else 0.97))
    assert 2.5 < mr.vol60([bar(x) for x in c]) < 3.5
    assert mr.vol60([bar(10)] * 30) is None

def test_volatility_filter_blocks_calm_stock_and_allows_volatile(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "neutral"; e.mkt.spy_above200 = True
    e.r["swing"]["mr"]["vol_min"] = 1.75
    assert e._mr_scan(NOW) == 0 and not b.orders       # calm synthetic stock, 60d vol < 1.75%
    e.r["swing"]["mr"]["vol_min"] = 0.1
    assert e._mr_scan(NOW) == 1 and b.orders[0][2] == "buy"

def test_live_rules_have_volatility_filter():
    import yaml, pathlib
    live = yaml.safe_load((pathlib.Path(__file__).resolve().parent.parent / "rules.yaml").read_text())["swing"]["mr"]
    assert live["vol_min"] == 1.75


def test_zreg_measures_distance_below_trend_line():
    flat = [bar(100 + (0.1 if i % 2 else -0.1)) for i in range(20)]
    assert abs(mr.zreg(flat)) < 2
    c = [100 + 0.5 * i for i in range(19)] + [88.0]          # last close far below the rising line
    assert mr.zreg([bar(x) for x in c]) < -2
    assert mr.zreg([bar(10)] * 5) is None

def test_zreg_filter_blocks_shallow_dip_and_allows_deep_washout(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "neutral"; e.mkt.spy_above200 = True
    e.r["swing"]["mr"]["zreg_max"] = -9.0
    assert e._mr_scan(NOW) == 0 and not b.orders
    e.r["swing"]["mr"]["zreg_max"] = 0.0
    assert e._mr_scan(NOW) == 1

def test_live_rules_have_zreg_filter():
    import yaml, pathlib
    live = yaml.safe_load((pathlib.Path(__file__).resolve().parent.parent / "rules.yaml").read_text())["swing"]["mr"]
    assert live["zreg_max"] == -1.5 and live["zreg_window"] == 20

def _spy(ibs_low=True, vol_hi=True):
    out = []
    for i in range(30):
        out.append({"t": f"2026-10-{i+1:02d}T00:00:00Z" if i < 30 else "", "o": 100, "h": 101, "l": 99, "c": 100, "v": 1_000_000})
    out[-1].update(c=99.2 if ibs_low else 100.8, v=1_500_000 if vol_hi else 900_000)
    return out

def test_tilt_multiplier_flags_and_clip():
    m, d = mr.tilt_multiplier({}, _spy(True, True))          # dispersion unknown -> 0.75, IBS<0.3 -> 1.25, volume high -> 1.25
    assert abs(m - 0.75 * 1.25 * 1.25) < 1e-3 and "SPY IBS hi" in d
    m, _ = mr.tilt_multiplier({}, _spy(False, False))        # 0.75 ** 3 = 0.42 -> clipped to 0.5
    assert m == 0.5
    m, _ = mr.tilt_multiplier({}, [])                        # no SPY data: all low, still defined
    assert m == 0.5

def test_disp_pct_needs_history_and_ranks_today():
    import random
    random.seed(3)
    def series(vol):
        c = [100.0]; 
        for i in range(300): c.append(c[-1] * (1 + random.gauss(0, vol)))
        return [{"t": f"d{i:04d}", "c": x} for i, x in enumerate(c)]
    uni = {f"S{k}": series(0.01) for k in range(40)}
    assert 0 <= mr.disp_pct(uni) <= 1
    assert mr.disp_pct({"A": series(0.01)}) is None         # fewer than 30 stocks per day

def test_engine_scales_mr_size_by_tilt(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "neutral"; e.mkt.spy_above200 = True
    e.r["swing"]["mr"]["tilt"] = True
    b.bar_data[("SPY", "1Day")] = _spy(False, False)         # multiplier 0.5
    assert e._mr_scan(NOW) == 1
    low = b.orders[0][3] if len(b.orders[0]) > 3 else None
    b2, e2 = mk3(); _setup(b2, e2); e2.mkt.regime = "neutral"; e2.mkt.spy_above200 = True
    e2.r["swing"]["mr"]["tilt"] = False
    assert e2._mr_scan(NOW) == 1
    assert e._mr_tilt == 0.5 and b.orders[0][1] < b2.orders[0][1]       # smaller quantity with the tilt on

def test_live_rules_have_tilt_on():
    import yaml, pathlib
    live = yaml.safe_load((pathlib.Path(__file__).resolve().parent.parent / "rules.yaml").read_text())["swing"]["mr"]
    assert live["tilt"] is True


def _volatile_pullback():
    c = [50 + 0.4 * i for i in range(240)]
    c += [c[-1] * 0.985, c[-1] * 0.97, c[-1] * 0.955]
    d = [bar(x, 2_000_000, spread=x * 0.028) for x in c]
    d[-1]["h"] = d[-1]["c"] * 1.03; d[-1]["l"] = d[-1]["c"] * 0.995
    return d

def test_mr_high_atr_signal_not_blocked_by_generic_12pct_stop_cap(mk3):
    d = _volatile_pullback(); sig = mr.detect(d)
    assert sig and (sig.price - sig.stop) / sig.price > 0.12              # the stop really is wider than the generic cap
    b, e = mk3(); b.bar_data[("AAA", "1Day")] = d; b.snap["AAA"] = (d[-1]["c"], d[-2]["c"], 2e8)
    e.mkt.regime = "neutral"; e.mkt.spy_above200 = True
    assert e._mr_scan(NOW) == 1 and b.orders                                # entered with the wide stop
    assert abs(b.orders[0][3] - sig.stop) < 0.05
    b2, e2 = mk3(); b2.bar_data[("AAA", "1Day")] = d; b2.snap["AAA"] = (d[-1]["c"], d[-2]["c"], 2e8)
    e2.mkt.regime = "neutral"; e2.mkt.spy_above200 = True
    e2.r["swing"]["mr"].pop("max_stop_pct", None)                           # without the mr-specific cap the old behaviour blocks it
    assert e2._mr_scan(NOW) == 0

def test_live_rules_have_mr_stop_cap():
    import yaml, pathlib
    live = yaml.safe_load((pathlib.Path(__file__).resolve().parent.parent / "rules.yaml").read_text())["swing"]["mr"]
    assert live["max_stop_pct"] == 40

def test_market_gate_veto_is_journaled(mk3, monkeypatch):
    """a signal rejected by the market/sector gate used to vanish without a journal row"""
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    rows = []
    monkeypatch.setattr(e, "_gate", lambda sym, side: (False, "against market/sector: XBI lagging", 0.0))
    monkeypatch.setattr(e, "_j", lambda now, sym, headline="", v=None, strategy="", side="", action="", detail="": rows.append((sym, action, detail)))
    assert e._mr_scan(NOW) == 0 and not b.orders
    assert rows == [("AAA", "blocked", "mr_A: against market/sector: XBI lagging")]

def test_mr_scan_ignores_a_dead_ticker(mk3):
    """lab run 150: SQ (renamed XYZ) kept its 2025 history in the scan; a symbol whose bars stopped must not signal or count."""
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bull"; e.mkt.spy_above200 = True
    dead = [dict(x, t="2025-01-17T05:00:00Z") for x in uptrend_pullback()]
    live = [dict(x, t="2026-11-04T05:00:00Z") for x in _calm()]
    b.bar_data[("AAA", "1Day")] = dead; b.bar_data[("LIV", "1Day")] = live
    e.r["swing"]["watchlist"] = ["AAA", "LIV"]
    assert e._mr_scan(NOW) == 0 and not b.orders
    b.bar_data[("AAA", "1Day")] = [dict(x, t="2026-11-04T05:00:00Z") for x in dead]
    assert e._mr_scan(NOW) == 1


def _scan_rows():
    import csv
    with (bot.DATA / "mr_scan.csv").open(encoding="utf-8") as f: return list(csv.DictReader(f))

def test_closing_scan_is_recorded_with_what_it_saw(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "neutral"; e.mkt.spy_above200 = True
    e.swing_pass(NOW, 10)
    (row,) = _scan_rows()
    assert row["gate_open"] == "1" and row["signals"].startswith("AAA:mr_A:px=") and row["taken"] == "1" and int(row["symbols"]) >= 1

def test_closed_gate_scan_is_recorded_too(mk3):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "bear"; e.mkt.spy_above200 = False
    e.swing_pass(NOW, 10)
    (row,) = _scan_rows()
    assert row["gate_open"] == "0" and row["signals"] == "" and row["taken"] == "0"

def test_scan_record_failure_never_stops_trading(mk3, monkeypatch):
    b, e = mk3(); _setup(b, e); e.mkt.regime = "neutral"; e.mkt.spy_above200 = True
    (bot.DATA / "mr_scan.csv").mkdir()                    # cannot be opened as a file
    e.swing_pass(NOW, 10)
    assert b.orders and b.orders[0][2] == "buy"


def test_washout_age2_and_apply_age_tilt():
    from mr import washout_age2, apply_age_tilt
    assert washout_age2({"A": [{"c": 1}] * 3}) is None
    # yesterday oversold for all 40 stocks -> 2nd+ session
    down = [{"c": c} for c in [100, 101, 100, 101, 100, 101, 100, 99, 97, 94, 90, 85, 80]]
    assert washout_age2({f"S{i}": down for i in range(40)}) is True
    up = [{"c": c} for c in [100, 99, 100, 99, 100, 99, 100, 99, 100, 101, 102, 103, 80]]
    assert washout_age2({f"S{i}": up for i in range(40)}) is False
    assert apply_age_tilt(1.0, True) == 1.25 and apply_age_tilt(1.0, False) == 0.75
    assert apply_age_tilt(1.5, True) == 1.5 and apply_age_tilt(0.5, False) == 0.5 and apply_age_tilt(1.1, None) == 1.1
