"""Écart entre les pluies mesurées et les sources météo."""

from __future__ import annotations

import pandas as pd


def hydro_year(dates: pd.Series) -> pd.Series:
    return dates.dt.year.where(dates.dt.month >= 9, dates.dt.year - 1)


def rain_bias_table(
    stations: pd.DataFrame, weather: pd.DataFrame, zone_id: str, min_valid_share: float = 0.95
) -> pd.DataFrame:
    """Calcule les totaux annuels sur les jours où la station possède une mesure."""
    station_data = stations[stations["zone_id"] == zone_id][["station_name", "hydro_year", "date", "rain_mm"]]
    rows = []
    for (name, year), group in station_data.groupby(["station_name", "hydro_year"]):
        if group["rain_mm"].notna().mean() < min_valid_share:
            continue
        valid = group.dropna(subset=["rain_mm"])
        row = {"station": name, "hydro_year": year, "n_days": len(valid), "station_mm": valid["rain_mm"].sum()}
        for source, source_data in weather[weather["zone_id"] == zone_id].groupby("source"):
            merged = valid.merge(source_data[["date", "precip_mm"]], on="date", how="inner")
            row[f"{source}_mm"] = merged["precip_mm"].sum()
            row[f"{source}_corr"] = (
                valid["rain_mm"].corr(
                    merged.set_index("date")["precip_mm"].reindex(valid["date"]).reset_index(drop=True)
                )
                if len(merged) > 30
                else float("nan")
            )
        rows.append(row)
    if not rows:
        return pd.DataFrame(columns=["station", "hydro_year", "n_days", "station_mm"])
    return pd.DataFrame(rows).sort_values(["station", "hydro_year"]).reset_index(drop=True)
