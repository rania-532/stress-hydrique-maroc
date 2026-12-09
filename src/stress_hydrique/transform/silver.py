"""Couche propre (silver) : harmonisation et écriture des tables Parquet."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd

from ..config import Zone, load_station_map
from ..parsers.modis import load_modis_csv
from ..parsers.production import load_indicateurs, load_production, national_yield, reconcile_yields
from ..parsers.rain_stations import parse_many
from ..parsers.weather import parse_open_meteo_csv, parse_open_meteo_json, parse_power_csv, parse_power_json

log = logging.getLogger(__name__)
WEATHER_COLUMNS = ["zone_id", "source", "date", "precip_mm", "tmean_c", "tmax_c", "tmin_c"]


def _read_weather_file(path: Path, source: str) -> pd.DataFrame:
    if path.suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        return parse_power_json(payload) if source == "nasa_power" else parse_open_meteo_json(payload)
    return parse_power_csv(path) if source == "nasa_power" else parse_open_meteo_csv(path)


def build_weather_silver(raw_dir: Path) -> pd.DataFrame:
    """Construit la table météo quotidienne à partir des fichiers bruts."""
    frames = []
    for source in ("nasa_power", "open_meteo"):
        for path in sorted((raw_dir / source).glob("*.*")):
            if path.suffix not in {".json", ".csv"} or path.name.endswith(".meta.json"):
                continue
            frame = _read_weather_file(path, source)
            frame.insert(0, "source", source)
            frame.insert(0, "zone_id", path.stem)
            frames.append(frame)
    if not frames:
        return pd.DataFrame(columns=WEATHER_COLUMNS)
    output = pd.concat(frames, ignore_index=True)
    for column in WEATHER_COLUMNS:
        if column not in output:
            output[column] = float("nan")
    return (
        output[WEATHER_COLUMNS]
        .drop_duplicates(["zone_id", "source", "date"])
        .sort_values(["zone_id", "source", "date"])
        .reset_index(drop=True)
    )


def build_modis_silver(raw_dir: Path, zones: dict[str, Zone]) -> pd.DataFrame:
    point_to_zone = {point.id: zone.id for zone in zones.values() for point in zone.points}
    frames = [load_modis_csv(path) for path in sorted((raw_dir / "modis").glob("*.csv"))]
    if not frames:
        return pd.DataFrame()
    output = pd.concat(frames, ignore_index=True).drop_duplicates(["point_id", "date"])
    output["zone_id"] = output["point_id"].map(point_to_zone).fillna("inconnue")
    return output.sort_values(["zone_id", "point_id", "date"]).reset_index(drop=True)


def build_stations_silver(raw_dir: Path) -> pd.DataFrame:
    files = sorted((raw_dir / "stations").glob("*.xlsx"))
    frame = parse_many(files)
    if frame.empty:
        return frame
    frame["station_id"] = pd.to_numeric(frame["station_id"], errors="coerce").astype("Int64")
    frame["zone_id"] = frame["station_id"].map(load_station_map()).fillna("non_rattachee")
    for error in frame.attrs.get("errors", []):
        log.warning("Fichier de pluie ignoré : %s", error)
    return frame


def build_agri_silver(raw_dir: Path, quarantine_dir: Path) -> dict[str, pd.DataFrame]:
    """Construit les rendements et met le détail sans clé en quarantaine."""
    production_path = raw_dir / "data_gov_ma" / "production_vegetale.xlsx"
    indicators_path = raw_dir / "data_gov_ma" / "indicateurs.xlsx"
    if not production_path.exists():
        return {}
    production = load_production(production_path)
    quarantine_dir.mkdir(parents=True, exist_ok=True)
    detail = production[production["scope"] == "detail_sans_cle"]
    detail.to_parquet(quarantine_dir / "production_detail_sans_cle.parquet", index=False)
    result = {"national_yield": national_yield(production)}
    if indicators_path.exists():
        indicators = load_indicateurs(indicators_path)
        result["indicateurs"] = indicators
        result["yield_reconciliation"] = reconcile_yields(result["national_yield"], indicators)
    return result


def build_all_silver(raw_dir: Path, silver_dir: Path, quarantine_dir: Path, zones: dict[str, Zone]) -> dict[str, int]:
    """Construit toutes les tables silver et retourne leurs nombres de lignes."""
    silver_dir.mkdir(parents=True, exist_ok=True)
    tables = {
        "weather_daily": build_weather_silver(raw_dir),
        "modis_points": build_modis_silver(raw_dir, zones),
        "rain_stations_daily": build_stations_silver(raw_dir),
        **build_agri_silver(raw_dir, quarantine_dir),
    }
    counts = {}
    for name, frame in tables.items():
        if frame is None or frame.empty:
            log.warning("Table %s vide : ignorée", name)
            continue
        frame.to_parquet(silver_dir / f"{name}.parquet", index=False)
        counts[name] = len(frame)
    return counts
