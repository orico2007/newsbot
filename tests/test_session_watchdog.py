import importlib.util
from datetime import datetime, timezone
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("session_watchdog", ROOT / "scripts" / "session_watchdog.py")
wd = importlib.util.module_from_spec(spec); spec.loader.exec_module(wd)

def clock(now, is_open=False, nxt="2026-12-01T09:30:00-05:00"):
    return {"timestamp": now, "is_open": is_open, "next_open": nxt}

def api_with(jobs):
    def api(path):
        if "status=in_progress" in path: return {"workflow_runs": [{"id": 1}]}
        if "/jobs" in path: return {"jobs": jobs}
        return {"workflow_runs": []}
    return api

def run(c, jobs):
    sent = []
    return wd.tick(lambda: c, api_with(jobs), lambda: sent.append(1)), len(sent)

CRYPTO_ONLY = [{"name": "crypto", "status": "in_progress"}, {"name": "trade", "status": "completed"}]

def test_idle_far_from_open():
    assert run(clock("2026-12-01T05:00:00-05:00"), CRYPTO_ONLY) == ("idle", 0)

def test_dispatches_before_open_and_during_session_when_no_stock_job():
    assert run(clock("2026-12-01T08:15:00-05:00"), CRYPTO_ONLY) == ("dispatched", 1)
    assert run(clock("2026-12-01T12:00:00-05:00", True, "2026-12-02T09:30:00-05:00"), CRYPTO_ONLY) == ("dispatched", 1)

def test_no_duplicate_while_stock_job_active():
    for status in ("in_progress", "queued", "pending"):
        assert run(clock("2026-12-01T09:00:00-05:00"), [{"name": "trade", "status": status}]) == ("running", 0)

def test_workflow_runs_watchdog_and_chains_crypto_job():
    jobs = yaml.safe_load((ROOT / ".github/workflows/trade.yml").read_text(encoding="utf-8"))["jobs"]
    steps = jobs["crypto"]["steps"]
    assert any("session_watchdog.py" in s.get("run", "") for s in steps)
    chain = steps[-1]
    assert "stock_only]=false" in chain["run"] and "-gt 3600" in chain["run"] and "cancelled" in chain["if"]
    assert steps[0]["run"].startswith('echo "T0=')
    assert wd.LEAD_MIN < 100

def chain_api(active, recent):
    """active / recent: lists of (created_at, jobs) for runs still going and for the latest runs"""
    jobs = {i: j for i, (_, j) in enumerate(active + recent)}
    def api(path):
        if "/jobs" in path: return {"jobs": jobs[int(path.split("/")[2])]}
        if "status=in_progress" in path: return {"workflow_runs": [{"id": i} for i in range(len(active))]}
        if "status=" in path: return {"workflow_runs": []}
        return {"workflow_runs": [{"id": len(active) + i, "created_at": c} for i, (c, _) in enumerate(recent)]}
    return api

NOW = datetime(2026, 12, 9, 4, 7, tzinfo=timezone.utc)

def crypto(status="completed", conclusion="failure"):
    return [{"name": "crypto", "status": status, "conclusion": conclusion}]

def test_crypto_chain_dead_only_without_a_recent_or_active_crypto_job():
    skipped = ("2026-12-09T04:05:00Z", crypto(conclusion="skipped"))
    old = ("2026-12-08T15:41:00Z", crypto())
    assert wd.crypto_chain_dead(chain_api([], [skipped, old]), NOW)
    assert not wd.crypto_chain_dead(chain_api([("", crypto("in_progress", None))], [old]), NOW)
    assert not wd.crypto_chain_dead(chain_api([], [("2026-12-09T03:00:00Z", crypto())]), NOW)     # crashed 1 h ago: no loop

def test_stock_job_revives_the_chain_without_blocking_trading():
    steps = yaml.safe_load((ROOT / ".github/workflows/trade.yml").read_text(encoding="utf-8"))["jobs"]["trade"]["steps"]
    names = [s.get("run", "") for s in steps]
    i = next(k for k, r in enumerate(names) if "--revive-crypto" in r)
    assert steps[i]["continue-on-error"] is True and "bot.py --session" in names[i + 1]
