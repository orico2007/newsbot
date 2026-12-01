import importlib.util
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
