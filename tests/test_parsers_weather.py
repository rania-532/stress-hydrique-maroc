import pandas as pd

from stress_hydrique.parsers.weather import (
    parse_open_meteo_csv,
    parse_open_meteo_json,
    parse_power_csv,
    parse_power_json,
)


def test_power_csv_is_complete(fixtures_dir):
    df = parse_power_csv(fixtures_dir / "POWER_Point_Daily_20000101_20241231_030d40N_009d60W_LST.csv")
    assert len(df) == 9132
    assert df["precip_mm"].notna().all() and df["tmean_c"].notna().all()
    assert (df["precip_mm"] >= 0).all()
    assert df["date"].is_monotonic_increasing


def test_open_meteo_csv_is_complete(fixtures_dir):
    df = parse_open_meteo_csv(fixtures_dir / "open-meteo-30.33N9.60W5m.csv")
    assert len(df) == 9132
    assert df["precip_mm"].notna().all()


def test_power_json_parser_handles_fill_value():
    payload = {
        "properties": {
            "parameter": {
                "PRECTOTCORR": {"20240101": 1.5, "20240102": -999.0},
                "T2M": {"20240101": 12.0, "20240102": 13.0},
            }
        }
    }
    df = parse_power_json(payload)
    assert len(df) == 2
    assert pd.isna(df.loc[1, "precip_mm"])
    assert df.loc[0, "precip_mm"] == 1.5


def test_open_meteo_json_parser():
    payload = {
        "daily": {
            "time": ["2024-01-01", "2024-01-02"],
            "precipitation_sum": [0.0, 2.4],
            "temperature_2m_mean": [11.0, 12.5],
        }
    }
    df = parse_open_meteo_json(payload)
    assert df["precip_mm"].tolist() == [0.0, 2.4]
