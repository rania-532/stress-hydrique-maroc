import numpy as np
import pandas as pd
import pytest

from stress_hydrique.config import load_periods
from stress_hydrique.transform.gold import FEATURES, TARGET, TARGET_B, build_zone_dataset


def test_dataset_shape_and_no_nan_features(gold_dataset):
    assert set(gold_dataset["split"]) >= {"train", "valid", "test"}
    assert gold_dataset[FEATURES].notna().all().all()
    assert gold_dataset["date"].is_monotonic_increasing


def test_target_is_next_month_anomaly(gold_dataset):
    data = gold_dataset.set_index("date")
    for date in data.index[10:20]:
        next_date = date + pd.offsets.MonthBegin(1)
        if next_date in data.index and not np.isnan(data.loc[date, TARGET]):
            assert data.loc[date, TARGET] == pytest.approx(data.loc[next_date, "ndvi_anom"])


def test_scenario_b_target_is_next_month_spi(gold_dataset):
    data = gold_dataset.set_index("date")
    for date in data.index[10:20]:
        next_date = date + pd.offsets.MonthBegin(1)
        if next_date in data.index and not np.isnan(data.loc[date, TARGET_B]):
            assert data.loc[date, TARGET_B] == pytest.approx(data.loc[next_date, "spi3"])


def test_no_leakage_normal_uses_train_only(silver_env):
    modis = pd.read_parquet(silver_env["silver"] / "modis_points.parquet")
    weather = pd.read_parquet(silver_env["silver"] / "weather_daily.parquet")
    periods = load_periods()
    base = build_zone_dataset(modis, weather, "souss_massa", periods)
    tampered = modis.copy()
    tampered.loc[tampered["date"] >= "2022-09-01", "ndvi"] += 0.5
    other = build_zone_dataset(tampered, weather, "souss_massa", periods)
    assert np.allclose(base["ndvi_clim"], other["ndvi_clim"])
    train_rows = base["split"] == "train"
    assert np.allclose(base.loc[train_rows, TARGET].fillna(0), other.loc[train_rows, TARGET].fillna(0))


def test_no_leakage_spi_reference_uses_train_only(silver_env):
    modis = pd.read_parquet(silver_env["silver"] / "modis_points.parquet")
    weather = pd.read_parquet(silver_env["silver"] / "weather_daily.parquet")
    periods = load_periods()
    base = build_zone_dataset(modis, weather, "souss_massa", periods)
    tampered = weather.copy()
    tampered.loc[tampered["date"] >= "2022-09-01", "precip_mm"] *= 5
    other = build_zone_dataset(modis, tampered, "souss_massa", periods)
    early = base["date"] < "2020-01-01"
    assert np.allclose(base.loc[early, "spi3"], other.loc[early, "spi3"])
