"""מוריד היסטוריית נרות יומיים (כל העמודים) לקובץ אחד דחוס, כדי שאפשר יהיה לחקור מקומית בלי להריץ GitHub Actions בכל פעם."""
import gzip, json, os, sys, time, argparse
from datetime import datetime, timezone, timedelta
sys.path.insert(0, ".")
from broker import AlpacaBroker
import market
from rules_loader import load_rules

# non-equity ETFs for cross-asset research. Kept in a SEPARATE file: lab/sweep treat every symbol of the main cache as a stock.
CROSS = ["GLD", "HYG", "IEF", "LQD", "SHY", "TLT", "UUP"]

def fetch(b, syms, start):
    out, fails = {}, []
    for k, s in enumerate(syms):
        for attempt in range(3):
            try:
                bs = b.bars(s, "1Day", start)
                out[s] = [[x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]] for x in bs]
                break
            except Exception as e:
                time.sleep(2 * (attempt + 1))
                if attempt == 2: fails.append(s); print("failed", s, e)
        if k % 20 == 0: print(k, "/", len(syms), s, len(out.get(s, [])), flush=True)
        time.sleep(0.3)
    return out, fails

def save(out, fails, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f: json.dump(out, f, separators=(",", ":"))
    print(path, "symbols", len(out), "failed", fails, "bars", sum(len(v) for v in out.values()), "size", os.path.getsize(path))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--years", type=int, default=9); ap.add_argument("--out", default="bars_cache/bars.json.gz")
    ap.add_argument("--cross-out", default="", help="also write the cross-asset ETFs to this file")
    a = ap.parse_args()
    b = AlpacaBroker(paper=True); rules = load_rules()
    syms = sorted(set(rules["swing"]["watchlist"]) | set(market.SECTOR_OF) | set(market.SECTORS) | {"SPY", "QQQ", "IWM", "DIA", "VIXY"})
    start = (datetime.now(timezone.utc) - timedelta(days=365 * a.years + 30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    save(*fetch(b, syms, start), a.out)
    if a.cross_out: save(*fetch(b, [x for x in CROSS if x not in syms], start), a.cross_out)

if __name__ == "__main__": main()
