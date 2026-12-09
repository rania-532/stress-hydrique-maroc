import pandas as pd
import pytest

from stress_hydrique.quality.bias import rain_bias_table


def test_incomplete_years_are_excluded():
    dates = pd.date_range("2020-09-01", periods=365)
    stations = pd.DataFrame(
        {
            "zone_id": "z",
            "station_name": "s",
            "hydro_year": 2020,
            "date": dates,
            "rain_mm": [1.0] * 300 + [float("nan")] * 65,
        }
    )
    weather = pd.DataFrame(columns=["zone_id", "source", "date", "precip_mm"])
    assert rain_bias_table(stations, weather, "z").empty


def test_bias_table_has_station_total():
    dates = pd.date_range("2020-09-01", periods=20)
    stations = pd.DataFrame({"zone_id": "z", "station_name": "s", "hydro_year": 2020, "date": dates, "rain_mm": 1.0})
    weather = pd.DataFrame({"zone_id": "z", "source": "open_meteo", "date": dates, "precip_mm": 2.0})
    result = rain_bias_table(stations, weather, "z")
    assert result.loc[0, "station_mm"] == pytest.approx(20)
