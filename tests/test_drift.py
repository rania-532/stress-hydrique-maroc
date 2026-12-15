import numpy as np
import pandas as pd
import pytest

from stress_hydrique.monitoring.drift import drift_report, psi


def test_drift_detects_shift():
    rng = np.random.default_rng(0)
    reference = pd.DataFrame({"a": rng.normal(0, 1, 500), "b": rng.normal(0, 1, 500)})
    current = pd.DataFrame({"a": rng.normal(2, 1, 500), "b": rng.normal(0, 1, 500)})
    result = drift_report(reference, current, ["a", "b"]).set_index("feature")
    assert result.loc["a", "drift"] and not result.loc["b", "drift"]


def test_psi_of_identical_samples_is_zero():
    values = np.random.default_rng(1).normal(size=300)
    assert psi(values, values) == pytest.approx(0, abs=1e-6)
