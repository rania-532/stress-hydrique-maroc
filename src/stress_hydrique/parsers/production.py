"""Lecture des fichiers agricoles de data.gov.ma."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd


def load_production(path: str | Path) -> pd.DataFrame:
    """Normalise la production végétale et qualifie la portée de chaque ligne."""
    df = pd.read_excel(path)
    df.columns = [str(column).strip() for column in df.columns]
    df = df.rename(
        columns={
            "Occurrence": "campagne",
            "Filière": "filiere",
            "Produit": "produit",
            "Indicateur": "indicateur",
            "Valeur": "valeur",
        }
    )
    df["produit"] = df["produit"].astype(str).str.strip()
    df["filiere"] = df["filiere"].astype(str).str.strip()
    df["kind"] = np.where(df["indicateur"].astype(str).str.startswith("Prod"), "production", "superficie")
    df["valeur"] = pd.to_numeric(df["valeur"], errors="coerce")
    df["hydro_year"] = df["campagne"].astype(str).str[:4].astype(int)
    counts = df.groupby(["campagne", "produit", "kind"])["valeur"].transform("size")
    df["scope"] = np.where(counts == 1, "national", "detail_sans_cle")
    return df


def national_yield(df: pd.DataFrame, filiere: str = "Céréales") -> pd.DataFrame:
    """Calcule le rendement national en tonnes par hectare et par campagne."""
    subset = df[df["filiere"] == filiere]
    grouped = subset.groupby(["campagne", "hydro_year", "kind"])["valeur"].sum().unstack("kind")
    method = subset.groupby("campagne")["scope"].agg(
        lambda values: "national" if (values == "national").all() else "somme_detail"
    )
    output = grouped.reset_index()
    output["rdt_t_ha"] = output["production"] / output["superficie"]
    output["method"] = output["campagne"].map(method)
    return output.sort_values("hydro_year").reset_index(drop=True)[
        ["campagne", "hydro_year", "production", "superficie", "rdt_t_ha", "method"]
    ]


CAMPAIGN_RE = re.compile(r"^\d{4}/\d{2}$")


def load_indicateurs(path: str | Path) -> pd.DataFrame:
    """Normalise les indicateurs sectoriels sans transformer les zéros en manquants."""
    worksheet = openpyxl.load_workbook(path, data_only=True, read_only=True).active
    rows = list(worksheet.iter_rows(values_only=True))
    header_index = next(
        index
        for index, row in enumerate(rows)
        if any(isinstance(cell, str) and CAMPAIGN_RE.match(cell.strip()) for cell in row)
    )
    labels = {index: str(cell).strip() for index, cell in enumerate(rows[header_index]) if cell not in (None, "")}
    records, section = [], ""
    for row in rows[header_index + 1 :]:
        name = row[0].strip() if isinstance(row[0], str) else None
        if not name:
            continue
        numeric = [
            (label, float(row[index]))
            for index, label in labels.items()
            if index < len(row) and isinstance(row[index], int | float)
        ]
        if not numeric:
            section = name
            continue
        records.extend((section, name, label, value) for label, value in numeric)
    return pd.DataFrame(records, columns=["section", "indicateur", "campagne", "valeur"])


def reconcile_yields(
    prod_yield: pd.DataFrame, indic: pd.DataFrame, tolerance_qx: float = 0.3
) -> pd.DataFrame:
    """Compare le rendement calculé aux indicateurs publiés."""
    reference = indic[
        indic["section"].str.startswith("Rendement") & indic["indicateur"].str.startswith("Céréales")
    ].copy()
    reference["hydro_year"] = reference["campagne"].str[:4].astype(int)
    reference = reference[reference["campagne"].str.match(CAMPAIGN_RE)]
    merged = prod_yield.merge(reference[["hydro_year", "valeur"]], on="hydro_year", how="inner")
    merged["rdt_qx_ha_calcule"] = merged["rdt_t_ha"] * 10
    merged["ecart_qx_ha"] = (merged["rdt_qx_ha_calcule"] - merged["valeur"]).abs()
    merged["ok"] = merged["ecart_qx_ha"] <= tolerance_qx
    return merged[["campagne", "rdt_qx_ha_calcule", "valeur", "ecart_qx_ha", "ok"]].rename(
        columns={"valeur": "rdt_qx_ha_indicateurs"}
    )
