import review

def test_gather_collects_files(tmp_path):
    (tmp_path / "reports").mkdir()
    (tmp_path / "scorecard.md").write_text("SC", encoding="utf-8")
    (tmp_path / "reports" / "2026-10-28.md").write_text("R1", encoding="utf-8")
    g = review.gather(str(tmp_path))
    assert "SC" in g and "R1" in g and review.gather(str(tmp_path / "none")) == "(no data yet)"

def test_prompt_says_no_tools_and_carries_the_rules(tmp_path):
    # the 2026-12-06 review had no tools, "ran" shell commands anyway and reported their output as compromised
    r = tmp_path / "rules.yaml"; r.write_text("mode: paper {x}", encoding="utf-8")
    p = review.build_prompt("SC", str(r))
    assert "You have no tools" in p and "mode: paper {x}" in p and "SC" in p
    assert "rules.yaml (current)" not in review.build_prompt("SC", str(tmp_path / "none"))
