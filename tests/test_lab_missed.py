import sweep
from lab_missed import sim_missed, with_outage

def bars(closes):
    n = len(closes)
    return {"c": closes, "o": closes[:], "h": [c + 0.5 for c in closes], "l": [c - 0.5 for c in closes],
            "atr": [1.0] * n, "t": [f"2025-01-{d:02d}" for d in range(1, n + 1)]}

def test_no_missed_days_matches_reference_sim():
    A = bars([100, 99, 98, 101, 102, 103, 104, 105, 106, 107])
    a, b = sim_missed(A, 0), sweep.sim(A, 0, "long", 4.0, "prevhl", 7)
    assert a["te"] == b["te"] and abs(a["pnl_pct"] - b["pnl_pct"]) < 1e-9

def test_missed_day_delays_software_exit_but_not_the_stop():
    A = bars([100, 99, 98, 101, 99, 98, 97, 96, 95, 94])
    assert sim_missed(A, 0)["te"] == "2025-01-04"
    assert sim_missed(A, 0, {"2025-01-04"})["te"] == "2025-01-08"          # nothing else triggers: time stop, 7 sessions after entry
    B = bars([100, 99, 90, 101, 102, 103, 104, 105, 106, 107])
    assert sim_missed(B, 0, {"2025-01-03"})["te"] == "2025-01-03"          # broker stop still fills

def test_catch_up_fills_next_session_only_when_enabled():
    AS = {"X": bars([100, 99, 98, 101, 102, 103, 104, 105, 106, 107])}
    S = [dict(sym="X", i=1, d="2025-01-02", score=0)]
    miss = frozenset({"2025-01-02"})
    assert with_outage(AS, S, miss, False) == []
    assert with_outage(AS, S, miss, True)[0]["t"] == "2025-01-03"
