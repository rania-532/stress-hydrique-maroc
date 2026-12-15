"""Détection de dérive avec PSI et test de Kolmogorov-Smirnov."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def psi(reference, current, bins: int = 10) -> float:
    reference, current = np.asarray(reference, float), np.asarray(current, float)
    reference_valid = reference[~np.isnan(reference)]
    edges = np.unique(np.quantile(reference_valid, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        return 0.0
    edges[0], edges[-1] = -np.inf, np.inf
    ref_share = np.histogram(reference, edges)[0] / len(reference)
    cur_share = np.histogram(current, edges)[0] / len(current)
    ref_share, cur_share = np.clip(ref_share, 1e-4, None), np.clip(cur_share, 1e-4, None)
    return float(np.sum((cur_share - ref_share) * np.log(cur_share / ref_share)))


def drift_report(
    reference: pd.DataFrame,
    current: pd.DataFrame,
    columns: list[str],
    psi_threshold: float = 0.25,
    alpha: float = 0.01,
) -> pd.DataFrame:
    rows = []
    for column in columns:
        ref, cur = reference[column].dropna(), current[column].dropna()
        ks = stats.ks_2samp(ref, cur)
        value = psi(ref, cur)
        rows.append(
            {
                "feature": column,
                "psi": value,
                "ks_stat": float(ks.statistic),
                "ks_pvalue": float(ks.pvalue),
                "drift": bool(value > psi_threshold or ks.pvalue < alpha),
            }
        )
    return pd.DataFrame(rows)
