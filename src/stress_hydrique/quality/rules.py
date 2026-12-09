"""Règles de qualité sur la couche propre. Chaque règle renvoie un résultat."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd


@dataclass
class RuleResult:
    rule: str
    dataset: str
    severity: str
    passed: bool
    value: float | None
    threshold: str
    detail: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def check_weather(weather: pd.DataFrame) -> list[RuleResult]:
    out: list[RuleResult] = []
    for (zone, source), group in weather.groupby(["zone_id", "source"]):
        name = f"weather_daily[{zone}/{source}]"
        share = float(group["precip_mm"].notna().mean())
        out.append(RuleResult("precip_completeness", name, "critical", share >= 0.99, share, ">= 0.99"))
        duplicates = int(group["date"].duplicated().sum())
        out.append(RuleResult("unique_dates", name, "critical", duplicates == 0, duplicates, "== 0"))
        bad_rain = int(((group["precip_mm"] < 0) | (group["precip_mm"] > 500)).sum())
        out.append(RuleResult("precip_range_0_500", name, "critical", bad_rain == 0, bad_rain, "== 0"))
        bad_temp = int(((group["tmean_c"] < -20) | (group["tmean_c"] > 55)).sum())
        out.append(RuleResult("tmean_range", name, "critical", bad_temp == 0, bad_temp, "== 0"))
    return out


def check_modis(modis: pd.DataFrame, min_good: float = 0.85, max_water: float = 0.05) -> list[RuleResult]:
    out: list[RuleResult] = []
    duplicates = int(modis.duplicated(["point_id", "date"]).sum())
    out.append(RuleResult("unique_point_date", "modis_points", "critical", duplicates == 0, duplicates, "== 0"))
    bad_ndvi = int((~modis["ndvi"].between(-0.2, 1.0)).sum())
    out.append(RuleResult("ndvi_range", "modis_points", "critical", bad_ndvi == 0, bad_ndvi, "== 0"))
    for point_id, group in modis.groupby("point_id"):
        good, water = float(group["good"].mean()), float(group["water"].mean())
        out.append(
            RuleResult(
                "good_quality_share",
                f"modis[{point_id}]",
                "warning",
                good >= min_good,
                round(good, 3),
                f">= {min_good}",
            )
        )
        out.append(
            RuleResult(
                "water_flag_share",
                f"modis[{point_id}]",
                "warning",
                water < max_water,
                round(water, 3),
                f"< {max_water}",
            )
        )
    return out


def check_rain_stations(stations: pd.DataFrame, min_valid: float = 0.95) -> list[RuleResult]:
    out: list[RuleResult] = []
    negative = int((stations["rain_mm"] < 0).sum())
    out.append(RuleResult("no_negative_rain", "rain_stations_daily", "critical", negative == 0, negative, "== 0"))
    unknown = int((stations["flag"] == "unknown_code").sum())
    out.append(RuleResult("no_unknown_codes", "rain_stations_daily", "warning", unknown == 0, unknown, "== 0"))
    for (name, hydro_year), group in stations.groupby(["station_name", "hydro_year"]):
        valid = float(group["rain_mm"].notna().mean())
        out.append(
            RuleResult(
                "valid_days_share",
                f"station[{name}/{hydro_year}]",
                "warning",
                valid >= min_valid,
                round(valid, 3),
                f">= {min_valid}",
                "Un total annuel calculé sur une année incomplète est sous-estimé." if valid < min_valid else "",
            )
        )
    coordinates = stations[["station_id", "x", "y"]].drop_duplicates()
    missing = int(((coordinates["x"].fillna(0) == 0) & (coordinates["y"].fillna(0) == 0)).sum())
    out.append(
        RuleResult(
            "station_coordinates_present",
            "rain_stations_daily",
            "warning",
            missing == 0,
            missing,
            "== 0",
            "Coordonnées absentes : rattachement aux zones par hypothèse." if missing else "",
        )
    )
    return out


def check_yields(national: pd.DataFrame, reconciliation: pd.DataFrame | None) -> list[RuleResult]:
    out = []
    bad = int((~national["rdt_t_ha"].between(0.3, 4.0)).sum())
    out.append(
        RuleResult("cereal_yield_range", "national_yield", "critical", bad == 0, bad, "== 0 hors [0.3, 4.0] t/ha")
    )
    if reconciliation is not None and len(reconciliation):
        worst = float(reconciliation["ecart_qx_ha"].max())
        out.append(
            RuleResult(
                "yield_reconciliation",
                "national_yield vs indicateurs",
                "warning",
                worst <= 0.3,
                round(worst, 3),
                "<= 0.3 q/ha",
            )
        )
    return out
