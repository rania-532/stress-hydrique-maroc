"""SPI (Standardized Precipitation Index) calculé par mois calendaire."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def monthly_totals(daily_rain: pd.Series) -> pd.Series:
    return daily_rain.resample("MS").sum(min_count=1)


def spi(
    monthly: pd.Series, scale: int = 3, ref_years: tuple[int, int] | None = None, min_positive: int = 10
) -> pd.Series:
    """Standardise les cumuls sur ``scale`` mois avec une loi gamma."""
    accumulated = monthly.rolling(scale, min_periods=scale).sum()
    output = pd.Series(np.nan, index=accumulated.index, dtype=float)
    for month in range(1, 13):
        mask = accumulated.index.month == month
        values = accumulated[mask]
        reference = values
        if ref_years is not None:
            reference = values[(values.index.year >= ref_years[0]) & (values.index.year <= ref_years[1])]
        reference = reference.dropna()
        if len(reference) < 15:
            continue
        zero_share = float((reference <= 0).mean())
        positive = reference[reference > 0]
        if len(positive) < min_positive:
            continue
        shape, location, scale_parameter = stats.gamma.fit(positive, floc=0)
        cdf = zero_share + (1 - zero_share) * stats.gamma.cdf(
            values.clip(lower=0), shape, loc=location, scale=scale_parameter
        )
        cdf = np.clip(cdf, 1e-6, 1 - 1e-6)
        output[mask] = np.where(values.isna(), np.nan, stats.norm.ppf(cdf))
    return output.clip(-3, 3)
