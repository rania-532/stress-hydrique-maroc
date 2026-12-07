"""Lecture du CSV de résultats AppEEARS (produit MOD13Q1 v061, demande de type 'point')."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

GOOD_MODLAND = "0b00"  # VI produit, bonne qualité
LAND = "0b001"  # masque terre/eau : terre uniquement


def _find(columns: list[str], suffix: str) -> str:
    matches = [c for c in columns if c.endswith(suffix)]
    if len(matches) != 1:
        raise KeyError(f"Colonne se terminant par '{suffix}' : {len(matches)} trouvée(s)")
    return matches[0]


def load_modis_csv(path: str | Path) -> pd.DataFrame:
    """Tableau propre : point_id, category, lat, lon, date, ndvi, evi, good, water, reliability."""
    raw = pd.read_csv(path)
    cols = list(raw.columns)
    out = pd.DataFrame(
        {
            "point_id": raw["ID"].astype(str),
            "category": raw["Category"].astype(str),
            "lat": raw["Latitude"],
            "lon": raw["Longitude"],
            "date": pd.to_datetime(raw["Date"]),
            "ndvi": raw[_find(cols, "250m_16_days_NDVI")],
            "evi": raw[_find(cols, "250m_16_days_EVI")],
        }
    )
    modland = raw[_find(cols, "VI_Quality_MODLAND")].astype(str)
    land_water = raw[_find(cols, "VI_Quality_Land/Water_Mask")].astype(str)
    out["good"] = modland == GOOD_MODLAND
    out["water"] = land_water != LAND
    try:
        out["reliability"] = raw[_find(cols, "250m_16_days_pixel_reliability")]
    except KeyError:
        out["reliability"] = float("nan")
    return out.sort_values(["point_id", "date"]).reset_index(drop=True)
