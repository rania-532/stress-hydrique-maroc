from stress_hydrique.quality import rules
from stress_hydrique.quality.report import has_critical_failure, run_quality, summarize, write_report


def test_report_and_critical_flag(tmp_path):
    results = [
        rules.RuleResult("r1", "d", "critical", True, 0, "== 0"),
        rules.RuleResult("r2", "d", "warning", False, 3, "== 0", "test"),
    ]
    assert not has_critical_failure(results)
    assert summarize(results) == {"total": 2, "passed": 1, "failed_critical": 0, "failed_warning": 1}
    json_path, md_path = write_report(results, tmp_path)
    assert json_path.exists() and "Règles en échec" in md_path.read_text(encoding="utf-8")


def test_real_data_has_no_critical_failure_but_known_warnings(silver_env):
    results = run_quality(silver_env["silver"])
    assert len(results) > 20
    assert not has_critical_failure(results)
    failed = {result.rule for result in results if not result.passed}
    assert "station_coordinates_present" in failed
    assert "water_flag_share" in failed
