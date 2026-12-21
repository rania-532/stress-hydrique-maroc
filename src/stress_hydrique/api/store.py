"""Accès local en lecture seule aux artefacts produits par les sprints."""

from __future__ import annotations

import json

import pandas as pd

from .. import config


def _json_rows(frame: pd.DataFrame) -> list[dict]:
    values = frame.copy()
    for column in values.select_dtypes(include=["datetime", "datetimetz"]).columns:
        values[column] = values[column].dt.strftime("%Y-%m-%d")
    return json.loads(values.to_json(orient="records", date_format="iso"))


def zones() -> list[dict]:
    result = []
    for zone in config.load_zones(status="noyau").values():
        if zone.points:
            latitude, longitude = zone.weather_point()
        else:
            latitude, longitude = None, None
        result.append(
            {
                "id": zone.id,
                "name": zone.name,
                "role": zone.role,
                "status": zone.status,
                "latitude": latitude,
                "longitude": longitude,
            }
        )
    return result


def zone_exists(zone_id: str) -> bool:
    return zone_id in config.load_zones(status="noyau")


def gold(zone_id: str) -> pd.DataFrame:
    path = config.data_dir() / "gold" / f"{zone_id}_dataset.parquet"
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_parquet(path)


def timeseries(zone_id: str) -> list[dict]:
    frame = gold(zone_id)
    columns = [
        column
        for column in [
            "date",
            "target_date",
            "zone_id",
            "ndvi_month",
            "ndvi_clim",
            "ndvi_anom",
            "spi3",
            "rain_month",
            "tmean",
            "split",
        ]
        if column in frame.columns
    ]
    return _json_rows(frame[columns])


def forecast(zone_id: str, scenario: str) -> dict:
    suffix = "_B" if scenario.upper() == "B" else ""
    path = config.models_dir() / f"{zone_id}{suffix}_forecast.parquet"
    if not path.exists():
        raise FileNotFoundError(path)
    metrics_path = config.models_dir() / f"{zone_id}{suffix}_metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    rows = _json_rows(pd.read_parquet(path))
    future = next((row for row in rows if row.get("split") == "future"), None)
    return {
        "rows": rows,
        "scenario": scenario.upper(),
        "model": metrics.get("best_model"),
        "metrics": metrics.get("test"),
        "next_month": future,
    }


def quality() -> dict:
    path = config.reports_dir() / "quality_report.json"
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def sources() -> list[dict]:
    return [source for source in config.load_sources() if source.get("status") == "verified"]
