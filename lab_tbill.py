"""Lab run 241 (2026-12-17): T-bill interest on the champion's IDLE CASH (own idea; grep of the log for SGOV / BIL /
T-bill / money market found no test; runs 47 and 165 parked idle cash in SPY, which adds market risk).
Rules fixed before the first run: the champion's dollar book (10% x 12, 4/day, 90% gross cap, flat size) on 2021-2025;
each day the cash above a buffer (10% of equity; also 0% and 25%) earns that year's average 3-month T-bill yield minus an
ETF fee, and every dollar the book trades costs a half spread on the matching T-bill ETF sale or purchase.
Yields: FRED RIFLGFCM03NA annual averages (read 2026-12-17). Not a signal: no parameter is chosen on returns.
NOT available on the Alpaca PAPER account, which does not simulate dividends. Backtest only. Usage: python3 lab_tbill.py"""
import datetime

YIELD = {"2021": 0.04, "2022": 2.09, "2023": 5.28, "2024": 5.18, "2025": 4.21}   # % per year
FEE, HALF_SPREAD_BP, BUFFERS = 0.09, 0.5, (0.0, 0.10, 0.25)

def overlay(curve, exposure, traded, buffer=0.10, yields=YIELD, fee=FEE, half_spread_bp=HALF_SPREAD_BP):
    """curve: [(date, equity)] of the book with cash at 0%. exposure: date -> $ in positions; traded: date -> $ bought+sold.
    Returns the curve with interest and ETF costs added (compounded; the book itself is scaled along with the equity)."""
    out, eq, prev = [], curve[0][1], curve[0]
    out.append((prev[0], eq))
    for d, v in curve[1:]:
        day, base = prev
        idle = max(0.0, 1 - exposure.get(day, 0) / base - buffer)          # decided at yesterday's close
        days = (datetime.date.fromisoformat(d[:10]) - datetime.date.fromisoformat(day[:10])).days
        rate = max(0.0, yields[d[:4]] - fee) / 100 * days / 365
        cost = traded.get(d, 0) * half_spread_bp / 1e4 / v
        eq *= v / base + idle * rate - cost
        out.append((d, eq)); prev = (d, v)
    return out

def yearly(curve):
    last, start, out = curve[0][1], {}, {}
    for d, v in curve:
        start.setdefault(d[:4], last); out[d[:4]] = round((v / start[d[:4]] - 1) * 100, 2); last = v
    return out

def main():
    from lab_smallacct import simulate, live_trades, load, max_dd
    AS, ctx, bars, closes = load(); T = [t for t in live_trades(AS, ctx) if "2021" <= t["t"][:4] <= "2025"]
    cal = [d for d in AS["AAPL"]["t"] if "2021" <= d[:4] <= "2025"]
    R = simulate(T, closes, cal, cash0=1e5, size_pct=10, max_pos=12, per_day=4, gross_pct=90, whole=False)
    exposure, traded = {}, {}
    for p in R["taken"]:
        for d in cal:
            if p["t"] <= d < p["t_exit"]: exposure[d] = exposure.get(d, 0) + p["qty"] * closes[p["sym"]].get(d, p["px"])
        for d, x in ((p["t"], p["cost"]), (p["t_exit"], p["cost"] * (1 + p["pnl_pct"] / 100))):
            traded[d] = traded.get(d, 0) + x
    held = [exposure.get(d, 0) / v for d, v in R["curve"]]
    print(f"data 2021-2025, champion trades {len(R['taken'])} | avg invested {100 * sum(held) / len(held):.1f}% | "
          f"days fully in cash {100 * sum(h == 0 for h in held) / len(held):.0f}% | peak {100 * max(held):.0f}%")
    def show(name, curve):
        eq = [v for _, v in curve]; n = (datetime.date.fromisoformat(curve[-1][0][:10]) - datetime.date.fromisoformat(curve[0][0][:10])).days / 365
        print(f"{name:28} total {100 * (eq[-1] / eq[0] - 1):6.1f}%  per year {100 * ((eq[-1] / eq[0]) ** (1 / n) - 1):5.2f}%  "
              f"max DD {max_dd(eq):.1f}%  years {yearly(curve)}")
    show("champion, cash at 0%", R["curve"])
    for b in BUFFERS:
        show(f"+ T-bills, buffer {b:.0%}", overlay(R["curve"], exposure, traded, b))
    show("+ T-bills, costs x5", overlay(R["curve"], exposure, traded, half_spread_bp=5 * HALF_SPREAD_BP))
    show("+ T-bills, yield 2% flat", overlay(R["curve"], exposure, traded, yields={y: 2.0 for y in YIELD}))

if __name__ == "__main__":
    main()
