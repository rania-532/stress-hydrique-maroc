import json

import numpy as np
import pandas as pd
import pytest

from stress_hydrique.ml.train import train_zone


@pytest.fixture(scope="module")
def mlflow_uri(tmp_path_factory):
    return f"sqlite:///{tmp_path_factory.mktemp('mlflow') / 'mlflow.db'}"


def test_scenario_a_end_to_end(gold_dataset, tmp_path, mlflow_uri):
    report = train_zone(gold_dataset, "souss_massa", tmp_path, mlflow_uri=mlflow_uri, scenario="A")
    assert report["best_model"] in {"ridge", "random_forest", "hist_gradient_boosting"}
    for key in ("rmse", "rmse_persistence", "rmse_climatology", "skill_vs_persistence"):
        assert np.isfinite(report["test"][key])
    assert isinstance(report["promotion"]["promote"], bool)
    saved = json.loads((tmp_path / "souss_massa_metrics.json").read_text(encoding="utf-8"))
    assert saved["n_test"] > 10 and (tmp_path / "souss_massa_best.joblib").exists()
    forecast = pd.read_parquet(tmp_path / "souss_massa_forecast.parquet")
    assert {"y_true", "y_pred", "y_persistence"} <= set(forecast.columns)
    assert (forecast["split"] == "future").sum() == 1


def test_scenario_b_writes_separate_files(gold_dataset, tmp_path, mlflow_uri):
    report = train_zone(gold_dataset, "souss_massa", tmp_path, mlflow_uri=mlflow_uri, scenario="B")
    assert report["scenario"] == "B" and report["target"] == "target_next_spi3"
    assert (tmp_path / "souss_massa_B_metrics.json").exists()
    assert not (tmp_path / "souss_massa_metrics.json").exists()


def test_deterministic_with_fixed_seed(gold_dataset, tmp_path, mlflow_uri):
    first = train_zone(gold_dataset, "souss_massa", tmp_path / "first", mlflow_uri=mlflow_uri)
    second = train_zone(gold_dataset, "souss_massa", tmp_path / "second", mlflow_uri=mlflow_uri)
    assert first["test"]["rmse"] == pytest.approx(second["test"]["rmse"])


def test_too_few_rows_raises(gold_dataset, tmp_path, mlflow_uri):
    with pytest.raises(ValueError):
        train_zone(gold_dataset.head(30), "souss_massa", tmp_path, mlflow_uri=mlflow_uri)
