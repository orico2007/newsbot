"""Starts the stock session when GitHub's cron does not.

On Mon 2026-11-30 no scheduled run was created during the US session, so the bot did not trade that day.
This runs in the background of the (near-continuous) crypto job: every few minutes it asks Alpaca whether the
market is open or opens soon and, if no stock job is queued or running, dispatches one (stock_only=true).
It places no orders and never prints keys."""
import argparse, json, logging, os, subprocess, time
from datetime import datetime, timedelta, timezone
import requests

log = logging.getLogger("watchdog")
CLOCK_URL = "https://paper-api.alpaca.markets/v2/clock"
LEAD_MIN = 90          # below bot.session's early_minutes (100), so the dispatched session waits for the open

def market_near(clock, lead_min=LEAD_MIN):
    if clock.get("is_open"): return True
    t = datetime.fromisoformat
    return (t(clock["next_open"]) - t(clock["timestamp"])).total_seconds() <= lead_min * 60

def stock_job_active(api):
    """True if any run of trade.yml has a 'trade' (stock) job that has not completed"""
    for status in ("in_progress", "queued", "pending", "waiting"):
        for run in api(f"actions/workflows/trade.yml/runs?status={status}&per_page=20").get("workflow_runs", []):
            for job in api(f"actions/runs/{run['id']}/jobs").get("jobs", []):
                if job["name"] == "trade" and job["status"] != "completed": return True
    return False

def crypto_chain_dead(api, now, quiet_hours=2):
    """True if no 'crypto' job (which runs this watchdog) is waiting or running and none started in the last quiet_hours.
    The quiet period stops a restart loop when the crypto job itself keeps crashing."""
    for status in ("in_progress", "queued", "pending", "waiting"):
        for run in api(f"actions/workflows/trade.yml/runs?status={status}&per_page=20").get("workflow_runs", []):
            for job in api(f"actions/runs/{run['id']}/jobs").get("jobs", []):
                if job["name"] == "crypto" and job["status"] != "completed": return False
    cutoff = now - timedelta(hours=quiet_hours)
    t = lambda x: datetime.fromisoformat(x.replace("Z", "+00:00"))
    for run in api("actions/workflows/trade.yml/runs?per_page=50").get("workflow_runs", []):     # newest first
        if t(run["created_at"]) < cutoff: break
        for job in api(f"actions/runs/{run['id']}/jobs").get("jobs", []):
            if job["name"] == "crypto" and job.get("conclusion") != "skipped": return False
    return True

def tick(get_clock, api, dispatch):
    if not market_near(get_clock()): return "idle"
    if stock_job_active(api): return "running"
    dispatch()
    return "dispatched"

def _gh(*args):
    return subprocess.run(["gh", "api", *args], capture_output=True, text=True, check=True, timeout=60).stdout

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--minutes", type=float, default=345); ap.add_argument("--every", type=float, default=10)
    ap.add_argument("--revive-crypto", action="store_true", help="one check: restart the crypto chain if it is dead, then exit")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    repo = os.environ["GITHUB_REPOSITORY"]
    def clock():
        r = requests.get(CLOCK_URL, timeout=30, headers={"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"],
                                                         "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
        r.raise_for_status(); return r.json()
    api = lambda path: json.loads(_gh(f"repos/{repo}/{path}"))
    start = lambda stock_only: _gh("-X", "POST", f"repos/{repo}/actions/workflows/trade.yml/dispatches", "-f", "ref=main",
                                   "-f", f"inputs[stock_only]={stock_only}")
    if args.revive_crypto:
        dead = crypto_chain_dead(api, datetime.now(timezone.utc))
        if dead: start("false")
        log.info("crypto chain: %s", "restarted" if dead else "alive or started recently")
        return
    dispatch = lambda: start("true")
    end = time.monotonic() + args.minutes * 60
    while time.monotonic() < end:
        try: log.info("watchdog: %s", tick(clock, api, dispatch))
        except Exception as e: log.warning("watchdog check failed: %s", type(e).__name__)
        time.sleep(args.every * 60)

if __name__ == "__main__":
    main()
