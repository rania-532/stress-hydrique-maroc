import pandas as pd

from stress_hydrique.quality import rules


def test_rules_detect_problems():
    weather = pd.DataFrame(
        {
            "zone_id": ["z", "z"],
            "source": ["s", "s"],
            "date": pd.to_datetime(["2024-01-01", "2024-01-01"]),
            "precip_mm": [1.0, -5.0],
            "tmean_c": [10.0, 70.0],
        }
    )
    results = {result.rule: result for result in rules.check_weather(weather)}
    assert not results["unique_dates"].passed
    assert not results["precip_range_0_500"].passed
    assert not results["tmean_range"].passed


def test_incomplete_year_is_flagged(silver_env):
    stations = pd.read_parquet(silver_env["silver"] / "rain_stations_daily.parquet")
    flagged = {
        result.dataset
        for result in rules.check_rain_stations(stations)
        if result.rule == "valid_days_share" and not result.passed
    }
    assert len(flagged) == 1 and "MELLOUL" in next(iter(flagged)).upper()


def test_artificially_removed_days_are_flagged(silver_env):
    stations = pd.read_parquet(silver_env["silver"] / "rain_stations_daily.parquet")
    incomplete = stations.copy()
    agadir = incomplete.index[incomplete["station_name"].str.contains("ABHSMD")]
    incomplete.loc[agadir[:100], "rain_mm"] = float("nan")
    before = sum(
        not result.passed for result in rules.check_rain_stations(stations) if result.rule == "valid_days_share"
    )
    after = sum(
        not result.passed for result in rules.check_rain_stations(incomplete) if result.rule == "valid_days_share"
    )
    assert after > before
