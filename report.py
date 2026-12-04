"""דוח יומי: data/report.md + data/reports/YYYY-MM-DD.md - רווח/הפסד, עסקאות, חסימות, סקטורים."""
import csv, json, pathlib
from collections import Counter

JOURNAL_COLS = ["time", "symbol", "headline", "score", "direction", "event", "horizon", "strategy", "side", "action", "detail", "reason"]

def read_journal(path, day):
    p = pathlib.Path(path)
    if not p.exists(): return []
    with p.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if not rows: return []
    head, body = rows[0], rows[1:]
    if p.name == "journal.csv" and head != JOURNAL_COLS:      # old files had a shorter header than the rows written to them
        head = JOURNAL_COLS
    out = []
    for r in body:
        d = dict(zip(head, r))
        if (d.get("time") or "").startswith(day): out.append(d)
    return out

def broker_exits(trades_path, day, rows):
    """exits done by the broker (stop/target) never get an EXIT journal row; they only reach trades.csv when reconciled."""
    p = pathlib.Path(trades_path)
    if not p.exists(): return []
    journaled = {r["symbol"] for r in rows if r["action"] == "EXIT"}
    with p.open(encoding="utf-8-sig", newline="") as f:
        return [{"time": t["closed"], "symbol": t["symbol"], "strategy": t["strategy"], "action": "EXIT",
                 "detail": f"{t['reason']} {float(t['pnl_pct']):+.2f}%"} for t in csv.DictReader(f)
                if t["closed"].startswith(day) and t["strategy"] != "crypto" and t["symbol"] not in journaled]

def build(day, account, positions, rows, sectors=None, crypto_rows=None, closed=None):
    eq, last = float(account["equity"]), float(account["last_equity"])
    pnl = eq - last
    ent = [r for r in rows if r["action"] == "ENTER"]
    ex = sorted([r for r in rows if r["action"] == "EXIT"] + (closed or []), key=lambda r: r["time"])
    tr = [r for r in rows if r["action"] == "TRAIL"]
    blocked = Counter((r["detail"].split(" conf=")[0])[:60] for r in rows if r["action"] == "blocked")
    errors = [r for r in rows if r["action"] == "error"]
    L = [f"# Daily report {day}", "", f"- Equity: ${eq:,.2f}  |  Day P&L: **{pnl:+,.2f} ({(pnl / last * 100) if last else 0:+.2f}%)**",
         f"- Entries: {len(ent)}  |  Exits: {len(ex)}  |  Trailing-stop raises: {len(tr)}  |  Blocked ideas: {sum(blocked.values())}  |  Errors: {len(errors)}", ""]
    if sectors:
        L += ["## Market", f"Regime: **{sectors.get('regime')}**. Leading: " + ", ".join(f"{r['etf']} ({r['score']})" for r in sectors.get("ranked", [])[:3]) +
              ". Lagging: " + ", ".join(f"{r['etf']} ({r['score']})" for r in sectors.get("ranked", [])[-3:]), ""]
    if positions:
        L += ["## Open positions", "| Symbol | Side | Qty | Unrealized P&L |", "|---|---|---|---|"]
        for p in positions:
            L.append(f"| {p['symbol']} | {p.get('side', '')} | {p.get('qty', '')} | {float(p.get('unrealized_pl', 0) or 0):+,.2f} |")
        L.append("")
    if ent:
        L += ["## Entries", "| Time (UTC) | Symbol | Strategy | Side | Why |", "|---|---|---|---|---|"]
        for r in ent: L.append(f"| {r['time'][11:16]} | {r['symbol']} | {r['strategy']} | {r['side']} | {r['headline'][:70]} {r['detail'][:60]} |")
        L.append("")
    if ex:
        L += ["## Exits"] + [f"- {r['time'][11:16]} {r['symbol']} ({r['strategy']}): {r['detail']}" for r in ex] + [""]
    if blocked:
        L += ["## Why ideas were blocked"] + [f"- {n}x {why}" for why, n in blocked.most_common(8)] + [""]
    if crypto_rows:
        ce = [r for r in crypto_rows if r["action"] == "ENTER"]; cx = [r for r in crypto_rows if r["action"] == "EXIT"]
        L += ["## Crypto", f"Entries: {len(ce)}, exits: {len(cx)}"] + [f"- {r['symbol']}: {r['detail']}" for r in cx] + [""]
    return "\n".join(L)

def write(day, account, positions, journal_path, crypto_journal_path, sectors_path, out_dir="data"):
    sec = None
    sp = pathlib.Path(sectors_path)
    if sp.exists():
        try: sec = json.loads(sp.read_text(encoding="utf-8"))
        except Exception: pass
    rows = read_journal(journal_path, day)
    closed = broker_exits(pathlib.Path(journal_path).with_name("trades.csv"), day, rows)
    md = build(day, account, positions, rows, sec, read_journal(crypto_journal_path, day), closed)
    out = pathlib.Path(out_dir); (out / "reports").mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(md, encoding="utf-8")
    (out / "reports" / f"{day}.md").write_text(md, encoding="utf-8")
    return md
