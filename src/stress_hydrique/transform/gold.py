"""Couche Gold : jeu mensuel par zone, avec cible du mois suivant."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..indices.spi import spi

FEATURES = ["rain_c1", "rain_c2", "rain_c3", "rain_c6", "spi3", "tmean", "month_sin", "month_cos", "ndvi_anom"]
TARGET = "target_next_anom"
TARGET_B = "target_next_spi3"
SCENARIOS = {
    "A": {"target": TARGET, "persistence": "ndvi_anom", "suffix": ""},
    "B": {"target": TARGET_B, "persistence": "spi3", "suffix": "_B"},
}


def hydro_year_of(index: pd.DatetimeIndex) -> np.ndarray:
    return np.where(index.month >= 9, index.year, index.year - 1)


def monthly_ndvi(modis_zone: pd.DataFrame, good_only: bool = True) -> pd.Series:
    data = modis_zone[modis_zone["good"]] if good_only else modis_zone
    data = data.assign(month=data["date"].dt.to_period("M").dt.to_timestamp())
    per_point = data.groupby(["point_id", "month"])["ndvi"].mean()
    return per_point.groupby("month").mean().rename("ndvi_month")


def monthly_weather(weather_zone: pd.DataFrame) -> pd.DataFrame:
    weather = weather_zone.set_index("date").sort_index()
    return pd.DataFrame(
        {
            "rain_month": weather["precip_mm"].resample("MS").sum(min_count=1),
            "tmean": weather["tmean_c"].resample("MS").mean(),
        }
    )


def assign_split(hydro_years: np.ndarray, periods: dict) -> np.ndarray:
    output = np.full(len(hydro_years), "out", dtype=object)
    train, valid, test = periods["train_hydro_years"], periods["valid_hydro_years"], periods["test_hydro_years"]
    output[(hydro_years >= train[0]) & (hydro_years <= train[1])] = "train"
    output[(hydro_years >= valid[0]) & (hydro_years <= valid[1])] = "valid"
    output[(hydro_years >= test[0]) & (hydro_years <= test[1])] = "test"
    return output


def build_zone_dataset(
    modis: pd.DataFrame, weather: pd.DataFrame, zone_id: str, periods: dict, source: str = "open_meteo"
) -> pd.DataFrame:
    modis_zone = modis[modis["zone_id"] == zone_id]
    weather_zone = weather[(weather["zone_id"] == zone_id) & (weather["source"] == source)]
    if modis_zone.empty or weather_zone.empty:
        raise ValueError(f"Zone {zone_id} : données MODIS ou météo ({source}) absentes")

    ndvi = monthly_ndvi(modis_zone)
    weather_monthly = monthly_weather(weather_zone)
    index = pd.date_range(max(ndvi.index.min(), weather_monthly.index.min()), weather_monthly.index.max(), freq="MS")
    data = pd.DataFrame(index=index).join(ndvi).join(weather_monthly)
    for window in (1, 2, 3, 6):
        data[f"rain_c{window}"] = data["rain_month"].rolling(window, min_periods=window).sum()
    reference = (int(data.index.year.min()), periods["train_hydro_years"][1])
    data["spi3"] = spi(data["rain_month"], scale=3, ref_years=reference)
    data["month_sin"] = np.sin(2 * np.pi * data.index.month / 12)
    data["month_cos"] = np.cos(2 * np.pi * data.index.month / 12)
    data["hydro_year"] = hydro_year_of(pd.DatetimeIndex(data.index))
    train_end = periods["train_hydro_years"][1]
    training = data[data["hydro_year"] <= train_end]
    climatology = training.groupby(training.index.month)["ndvi_month"].mean()
    data["ndvi_clim"] = data.index.month.map(climatology)
    data["ndvi_anom"] = data["ndvi_month"] - data["ndvi_clim"]
    data[TARGET] = data["ndvi_anom"].shift(-1)
    data[TARGET_B] = data["spi3"].shift(-1)
    data["target_date"] = data.index + pd.offsets.MonthBegin(1)
    data["split"] = assign_split(hydro_year_of(pd.DatetimeIndex(data["target_date"])), periods)
    complete = data[FEATURES].notna().all(axis=1)
    last_complete = data.index[complete].max()
    data.loc[complete & data[TARGET].isna() & (data.index == last_complete), "split"] = "future"
    data = data[complete].copy()
    data.index.name = "date"
    data.insert(0, "zone_id", zone_id)
    return data.reset_index()


def build_all_gold(silver_dir, gold_dir, periods, zones, source="open_meteo") -> dict[str, int]:
    modis = pd.read_parquet(silver_dir / "modis_points.parquet")
    weather = pd.read_parquet(silver_dir / "weather_daily.parquet")
    gold_dir.mkdir(parents=True, exist_ok=True)
    source_dir = gold_dir / source
    source_dir.mkdir(parents=True, exist_ok=True)
    counts = {}
    for zone in zones.values():
        if zone.status != "noyau":
            continue
        try:
            dataset = build_zone_dataset(modis, weather, zone.id, periods, source)
        except ValueError:
            continue
        path = gold_dir / f"{zone.id}_dataset.parquet"
        dataset.to_parquet(path, index=False)
        dataset.to_parquet(source_dir / path.name, index=False)
        counts[zone.id] = len(dataset)
    return counts
