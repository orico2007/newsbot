import lab_oos as O
import lab_oosexit as X

def test_run_restores_hold_and_stop(monkeypatch):
    seen = []
    monkeypatch.setattr(O, "signals", lambda AS, gate, mode: seen.append((O.HOLD, O.STOP)) or [])
    monkeypatch.setattr(O, "taken", lambda t: {"trades": t})
    X.run({}, {}, "max2", 3, 2.0, O.FULL, "2000", "2001")
    assert seen == [(3, 2.0)] and (O.HOLD, O.STOP) == (7, 4.0)

def test_tighter_stop_exits_earlier():
    A = {"t": list("abcdefghij"), "c": [100.0, 97, 95, 90, 89, 88, 87, 86, 85, 84], "atr": [2.0] * 10, "s5": [None] * 10}
    old = O.STOP
    try:
        O.STOP = 2.0; tight = O.sim(A, 0, "max2")
        O.STOP = X.NONE; none = O.sim(A, 0, "max2")
    finally:
        O.STOP = old
    assert tight["te"] == "c" and none["te"] == "h"          # stop at 95 vs hold limit of 7 sessions
