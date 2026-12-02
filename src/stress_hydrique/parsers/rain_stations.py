"""Lecture des fichiers Excel de pluie journalière (portail data.gov.ma).
 
Un fichier = une station = une année hydrologique (1er septembre au 31 août), avec une grille
de 31 jours x 12 mois. Cases vides ou 'M' = manquant ; 'T' = trace (compté 0 mm, signalé).
"""
 
from __future__ import annotations
 
import datetime as dt
import re
from pathlib import Path
import numpy as np
import openpyxl
import pandas as pd
 
MONTHS = {
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "décembre": 12,
    "janvier": 1,
    "février": 2,
    "mars": 3,
    "avril": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "août": 8,
}
HYDRO_YEAR_RE = re.compile(r"(\d{4})\s*/\s*(\d{4})")
 
 
class RainFileError(ValueError):
    """Le fichier ne respecte pas la mise en page attendue."""
 
 
def _cell(row: tuple, idx: int):
    return row[idx] if idx < len(row) else None
 
 
def _read_meta(rows: list[tuple]) -> dict:
    meta = {"station_name": None, "station_id": None, "hydro_year": None, "x": None, "y": None, "z": None}
    for row in rows[:6]:
        for i, value in enumerate(row):
            if isinstance(value, str):
                text = value.strip()
                if text == "Nom:":
                    meta["station_name"] = str(_cell(row, i + 1)).strip()
                elif text.startswith("N° Station"):
                    meta["station_id"] = _cell(row, i + 1)
                    for key, label in (("x", "X:"), ("y", "Y:"), ("z", "Z:")):
                        for j, other in enumerate(row):
                            if isinstance(other, str) and other.strip() == label:
                                meta[key] = _cell(row, j + 1)
                else:
                    match = HYDRO_YEAR_RE.fullmatch(text)
                    if match:
                        meta["hydro_year"] = int(match.group(1))
    if meta["hydro_year"] is None:
        raise RainFileError("Année hydrologique introuvable (attendu : 'AAAA/AAAA')")
    return meta
 
 
def _convert(value) -> tuple[float, str]:
    """Retourne (valeur en mm ou NaN, drapeau)."""
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return np.nan, "missing"
    if isinstance(value, str):
        code = value.strip().upper()
        if code == "T":
            return 0.0, "trace"
        if code == "M":
            return np.nan, "missing"
        try:
            return float(code.replace(",", ".")), "ok"
        except ValueError:
            return np.nan, "unknown_code"
    return float(value), "ok"
 
 
def parse_rain_station_file(path: str | Path) -> pd.DataFrame:
    """Transforme un fichier Excel en tableau journalier propre (une ligne par jour)."""
    workbook = openpyxl.load_workbook(path, data_only=True, read_only=True)
    rows = list(workbook.active.iter_rows(values_only=True))
    workbook.close()
    meta = _read_meta(rows)
 
    header_idx = next(
        (i for i, r in enumerate(rows) if isinstance(_cell(r, 1), str) and r[1].strip() == "Jour"),
        None,
    )
    if header_idx is None:
        raise RainFileError("Ligne d'en-tête 'Jour' introuvable")
month_cols = {
        j: MONTHS[str(v).strip().lower()]
        for j, v in enumerate(rows[header_idx])
        if isinstance(v, str) and v.strip().lower() in MONTHS
    }
    if len(month_cols) != 12:
        raise RainFileError(f"12 mois attendus, {len(month_cols)} trouvés")
 
    start_year = meta["hydro_year"]
    records = []
    for row in rows[header_idx + 1 : header_idx + 32]:
        day = _cell(row, 1)
        if not isinstance(day, int | float):
            continue
        for col, month in month_cols.items():
            year = start_year if month >= 9 else start_year + 1
            try:
                date = dt.date(year, month, int(day))
            except ValueError:  # 30 février, 31 avril...
                continue
            rain, flag = _convert(_cell(row, col))
            records.append((date, rain, flag))
 
    df = pd.DataFrame(records, columns=["date", "rain_mm", "flag"])
    df["date"] = pd.to_datetime(df["date"])
    df.insert(0, "station_id", meta["station_id"])
    df.insert(1, "station_name", meta["station_name"])
    df.insert(2, "hydro_year", start_year)
    df["x"], df["y"], df["z"] = meta["x"], meta["y"], meta["z"]
    return df.sort_values("date").reset_index(drop=True)
 
 
def parse_many(paths: list[str | Path]) -> pd.DataFrame:
    """Concatène plusieurs fichiers ; ignore (en le signalant) ceux qui sont illisibles."""
    frames, errors = [], []
    for path in paths:
        try:
            frames.append(parse_rain_station_file(path))
        except (RainFileError, KeyError, OSError) as exc:
            errors.append((str(path), str(exc)))
    out = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    out.attrs["errors"] = errors
    return out
