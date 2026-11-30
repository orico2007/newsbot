"""The challenger champion must describe the live mean-reversion setup, otherwise PROMOTE-CANDIDATE flags are meaningless."""
import pathlib
import challenger
import lab_filteraudit as FA
import rules_loader


def test_champion_filters_match_live_rules():
    mr = rules_loader.load_rules(str(pathlib.Path(__file__).resolve().parents[1] / "rules.yaml"))["swing"]["mr"]
    assert FA.LIVE["breadth"] == mr["breadth_min"]
    assert FA.LIVE["vol"] == mr["vol_min"]
    assert FA.LIVE["z"] == mr["zreg_max"]
    assert FA.LIVE["hold"] == mr["hold_days"]
    assert FA.LIVE["stop"] == mr["stop_atr"]
    assert FA.LIVE["gate"] == mr["gate"] == "spy200"
    assert mr["tilt"] is True and mr["zreg_window"] == 20
    assert challenger.DEF_PORT["per_day"] == mr["new_per_day"]


def test_champion_row_is_live_like():
    name, _, kw, kind = challenger.VARIANTS[0]
    assert name == challenger.CHAMPION and kind == "live_like" and kw == challenger.DEF_PORT


def test_stack3cap_clips(monkeypatch):
    day = "2025-01-02"
    for hi, expected in ((True, 1.5), (False, 0.5)):
        monkeypatch.setattr(challenger, "disp_rank", lambda: {day: 0.9 if hi else 0.1})
        monkeypatch.setattr(challenger, "spy_ibs", lambda: {day: 0.1 if hi else 0.9})
        monkeypatch.setattr(challenger, "spy_volratio", lambda: {day: 1.5 if hi else 0.5})
        out = challenger.stack3cap([{"t": day, "pnl_pct": 2.0, "R": 1.0}])
        assert out[0]["pnl_pct"] == 2.0 * expected and out[0]["R"] == expected


def test_reference_only_row_is_never_a_candidate():
    ref = next(iter(challenger.REFERENCE_ONLY))
    base = dict(n=10, win=60, mdd=1, sharpe=1, l12_n=5, l12_win=60)
    rows = [dict(base, name=challenger.CHAMPION, pf=2.0, ret=10, l12_pf=2.0, years={"2025": 2.0}),
            dict(base, name=ref, pf=9.0, ret=90, l12_pf=9.0, years={"2025": 9.0})]
    line = next(l for l in challenger.markdown(rows, "2026-01-01").splitlines() if l.startswith(f"| {ref}"))
    assert "PROMOTE-CANDIDATE" not in line and "reference only" in line
