import json, bot, report
from helpers import *
from broker import MockBroker
from test_engine import clock
from test_v3_engine import NOW

def test_report_contents(tmp_path):
    day = "2026-10-29"
    j = tmp_path / "j.csv"
    j.write_text("time,symbol,headline,score,direction,event,horizon,strategy,side,action,detail,reason\n"
                 f"{day}T14:00:00+00:00,AAA,Big win,9,bullish,x,intraday,day,long,ENTER,buy qty=10,r\n"
                 f"{day}T15:00:00+00:00,AAA,,,,,,day,long,EXIT,end-of-day flatten,\n"
                 f"{day}T15:01:00+00:00,BBB,h,9,bullish,x,intraday,day,long,blocked,cooldown after recent exit,r\n"
                 "2026-10-28T10:00:00+00:00,OLD,h,9,bullish,x,intraday,day,long,ENTER,old,r\n", encoding="utf-8")
    md = report.write(day, {"equity": "101000", "last_equity": "100000"}, [{"symbol": "AAA", "side": "long", "qty": "5", "unrealized_pl": "12.5"}],
                      j, tmp_path / "none.csv", tmp_path / "none.json", tmp_path)
    assert "+1,000.00 (+1.00%)" in md and "Entries: 1" in md and "OLD" not in md and "cooldown" in md
    assert (tmp_path / "reports" / f"{day}.md").exists()

def test_report_lists_broker_stop_exits_from_trades_csv(tmp_path):
    day = "2026-12-03"
    j = tmp_path / "journal.csv"
    j.write_text(",".join(report.JOURNAL_COLS) + "\n" + f"{day}T20:45:00+00:00,ABBV,,,,,,swing,long,EXIT,time stop 21d,\n", encoding="utf-8")
    (tmp_path / "trades.csv").write_text("closed,symbol,strategy,pattern,side,entry,exit,pnl_pct,R,held_days,entry_slip_pct,reason\n"
        f"{day}T14:35:00+00:00,F,swing,fib_pullback,long,12.32,11.34,-7.955,-1.01,2,0.041,stop/target/other\n"
        f"{day}T20:47:00+00:00,ABBV,swing,x,long,1,1,-2.8,,,,stop/target/other\n"
        f"{day}T10:00:00+00:00,BTCUSD,crypto,x,long,1,1,1.0,,,,stop\n"
        "2026-12-02T14:00:00+00:00,OLD,swing,x,long,1,1,1.0,,,,stop\n", encoding="utf-8")
    md = report.write(day, {"equity": "1", "last_equity": "1"}, [], j, tmp_path / "none.csv", tmp_path / "none.json", tmp_path)
    assert "F (swing): stop/target/other -7.9" in md
    assert "Exits: 2" in md and md.count("ABBV (swing)") == 1 and "BTCUSD" not in md and "OLD" not in md

def test_engine_writes_report_near_close_once(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path); bot.STATE_FILE = tmp_path / "s.json"; bot.JOURNAL = tmp_path / "j.csv"
    b = MockBroker(); b._news = []; b._clock = clock(3)
    e = bot.Engine(b, FakeBrain(1, "neutral"), R, bot.roll({}), None)
    e.step(NOW)
    assert (tmp_path / "data" / "report.md").exists() or (bot.DATA / "report.md").exists()
    assert e.state["report_done"]

def test_backtest_disabled_detectors_are_skipped(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path); bot.STATE_FILE = tmp_path / "s.json"; bot.JOURNAL = tmp_path / "j.csv"
    monkeypatch.setattr(bot, "DATA", tmp_path)
    (tmp_path / "backtest.json").write_text(json.dumps({"disabled": ["flag"]}), encoding="utf-8")
    b = MockBroker(); e = bot.Engine(b, FakeBrain(1, "neutral"), R, bot.roll({}), None)
    assert e._disabled_patterns() == {"flag"}
