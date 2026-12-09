import numpy as np
import pandas as pd

from stress_hydrique.indices.spi import spi


def _gamma_series(seed=0):
    rng = np.random.default_rng(seed)
    index = pd.date_range("1980-01-01", periods=12 * 40, freq="MS")
    return pd.Series(rng.gamma(2.0, 20.0, len(index)), index=index)


def test_spi_is_standardised_on_gamma_rain():
    output = spi(_gamma_series(), scale=3).dropna()
    assert abs(output.mean()) < 0.2 and 0.8 < output.std() < 1.2
    assert spi(_gamma_series(), scale=3).iloc[:2].isna().all()


def test_spi_orders_dry_below_wet():
    dry = _gamma_series(1)
    dry.iloc[-3:] = 0.5
    wet = dry.copy()
    wet.iloc[-3:] = 200
    assert spi(dry, 3).iloc[-1] < -1.5 < 1.5 < spi(wet, 3).iloc[-1]


def test_spi_handles_months_without_rain():
    series = _gamma_series(2)
    series[series.index.month.isin([7, 8])] = 0.0
    output = spi(series, 1)
    assert output.notna().sum() > 0 and np.isfinite(output.dropna()).all()
