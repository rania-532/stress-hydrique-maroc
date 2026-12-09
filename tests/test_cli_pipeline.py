import pandas as pd

from stress_hydrique import cli


def test_stage_build_quality_gold(tmp_path, monkeypatch, fixtures_dir):
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path / "reports"))
    assert cli.main(["stage-demo", "--fixtures", str(fixtures_dir)]) == 0
    assert cli.main(["build-silver"]) == 0
    assert cli.main(["quality"]) == 0
    assert (tmp_path / "reports/quality_report.json").exists()
    assert cli.main(["build-gold", "--source", "open_meteo"]) == 0
    gold = list((tmp_path / "data/gold").glob("*_dataset.parquet"))
    assert gold
    assert all(len(pd.read_parquet(path)) > 0 for path in gold)


def test_quality_returns_error_code_on_critical_failure(tmp_path, monkeypatch, fixtures_dir):
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path / "reports"))
    assert cli.main(["stage-demo", "--fixtures", str(fixtures_dir)]) == 0
    assert cli.main(["build-silver"]) == 0
    weather_path = tmp_path / "data/silver/weather_daily.parquet"
    weather = pd.read_parquet(weather_path)
    weather.loc[weather.index[:5], "precip_mm"] = -10.0
    weather.to_parquet(weather_path, index=False)
    assert cli.main(["quality"]) == 1
