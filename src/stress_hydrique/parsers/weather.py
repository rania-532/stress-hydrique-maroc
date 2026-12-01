"""Lecture des séries météo : NASA POWER et Open-Meteo (CSV enregistrés ou réponses JSON).

Sortie standard : date, precip_mm, tmean_c (et tmax_c, tmin_c si disponibles).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

POWER_FILL = -999.0


def parse_power_csv(path: str | Path) -> pd.DataFrame:
    """CSV de NASA POWER (en-tête de métadonnées, puis une ligne 'YEAR,DOY,...')."""
    lines = Path(path).read_text(encoding="utf-8", errors="ignore").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("YEAR,DOY"))
    df = pd.read_csv(path, skiprows=start)
    df = df.replace(POWER_FILL, np.nan)
    date = pd.to_datetime(df["YEAR"].astype(str)) + pd.to_timedelta(df["DOY"] - 1, unit="D")
    out = pd.DataFrame({"date": date, "precip_mm": df["PRECTOTCORR"], "tmean_c": df["T2M"]})
    for src, dst in (("T2M_MAX", "tmax_c"), ("T2M_MIN", "tmin_c")):
        if src in df:
            out[dst] = df[src]
    return out


def parse_power_json(payload: dict) -> pd.DataFrame:
    """Réponse JSON de l'API NASA POWER : properties.parameter.{PARAM: {AAAAMMJJ: valeur}}."""
    params = payload["properties"]["parameter"]
    frame = pd.DataFrame(params)
    frame.index = pd.to_datetime(frame.index, format="%Y%m%d")
    frame = frame.replace(POWER_FILL, np.nan)
    out = pd.DataFrame({"date": frame.index, "precip_mm": frame["PRECTOTCORR"].values, "tmean_c": frame["T2M"].values})
    for src, dst in (("T2M_MAX", "tmax_c"), ("T2M_MIN", "tmin_c")):
        if src in frame:
            out[dst] = frame[src].values
    return out.reset_index(drop=True)


def parse_open_meteo_csv(path: str | Path) -> pd.DataFrame:
    """CSV exporté d'Open-Meteo (quelques lignes de métadonnées, puis une ligne 'time,...')."""
    lines = Path(path).read_text(encoding="utf-8", errors="ignore").splitlines()
    start = next(i for i, line in enumerate(lines) if line.lower().startswith("time"))
    df = pd.read_csv(path, skiprows=start)
    rain_col = next(c for c in df.columns if c.startswith("precipitation_sum"))
    temp_col = next(c for c in df.columns if c.startswith("temperature_2m_mean"))
    return pd.DataFrame({"date": pd.to_datetime(df["time"]), "precip_mm": df[rain_col], "tmean_c": df[temp_col]})


def parse_open_meteo_json(payload: dict) -> pd.DataFrame:
    """Réponse JSON de l'API archive Open-Meteo : daily.{time, precipitation_sum, ...}."""
    daily = payload["daily"]
    return pd.DataFrame(
        {
            "date": pd.to_datetime(daily["time"]),
            "precip_mm": daily["precipitation_sum"],
            "tmean_c": daily["temperature_2m_mean"],
        }
    )
