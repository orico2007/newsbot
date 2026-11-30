import itertools
import lab_ensemble as E

def test_votes_matches_brute_force_over_all_configs():
    for vol, z, br in [(1.4, -2.0, 0.2), (1.5, -1.25, 0.07), (1.8, -1.6, 0.11), (2.5, -3.0, 0.5), (1.75, -1.3, 0.099)]:
        brute = sum(vol >= v and z < zz and br >= b for v, zz, b in itertools.product(E.VOL, E.ZS, E.BR))
        assert E.votes(vol, z, br) == brute

def test_votes_extremes_and_missing_facts():
    assert E.N == 27 and E.votes(3.0, -3.0, 0.5) == 27
    assert E.votes(None, -3.0, 0.5) == 0 and E.votes(3.0, None, 0.5) == 0

def test_live_config_is_the_middle_of_the_grid():
    import lab_filteraudit as FA
    assert (E.VOL[1], E.ZS[1], E.BR[1]) == (FA.LIVE["vol"], FA.LIVE["z"], FA.LIVE["breadth"])

def test_select_and_vote_sized_use_share_and_early_years_only():
    T = [{"t": "2021-05-03", "share": 4 / 27, "pnl_pct": 1.0}, {"t": "2023-05-03", "share": 8 / 27, "pnl_pct": 1.0},
         {"t": "2025-05-03", "share": 27 / 27, "pnl_pct": 1.0}]
    assert len(E.select(T, 8)) == 2 and len(E.select(T, 4)) == 3
    norm = E.norm_of(T)
    assert abs(norm - 6 / 27) < 1e-12
    S = E.vote_sized(T, norm)
    assert abs(S[1]["pnl_pct"] - 4 / 3) < 1e-12 and T[1]["pnl_pct"] == 1.0

def test_rank_corr_handles_ties():
    assert abs(E.rank_corr([1, 2, 2, 5], [10, 20, 20, 90]) - 1) < 1e-12
    assert abs(E.rank_corr([1, 2, 3], [3, 2, 1]) + 1) < 1e-12
