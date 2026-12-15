"""Entraînement, comparaison, suivi MLflow et sauvegarde des modèles."""

from __future__ import annotations

import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ..transform.gold import FEATURES, SCENARIOS
from . import metrics
from .promotion import decide_promotion

SEED = 42


def candidate_models() -> dict:
    return {
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=10.0)),
        "random_forest": RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=SEED, n_jobs=1),
        "hist_gradient_boosting": HistGradientBoostingRegressor(
            max_depth=3, learning_rate=0.05, max_iter=200, random_state=SEED
        ),
    }


def _eval(y_true, y_pred, y_persist) -> dict:
    values = {"rmse": metrics.rmse(y_true, y_pred), "mae": metrics.mae(y_true, y_pred)}
    values["rmse_persistence"] = metrics.rmse(y_true, y_persist)
    values["rmse_climatology"] = metrics.rmse(y_true, np.zeros(len(y_true)))
    values["skill_vs_persistence"] = metrics.skill_score(values["rmse"], values["rmse_persistence"])
    values["skill_vs_climatology"] = metrics.skill_score(values["rmse"], values["rmse_climatology"])
    return values


def _artifact_location(uri: str) -> str | None:
    if uri.startswith("sqlite:///"):
        return (Path(uri.removeprefix("sqlite:///")).resolve().parent / "mlartifacts").as_uri()
    return None


def _log_mlflow(uri: str, experiment: str, run_name: str, params: dict, values: dict, artifacts: list[Path]) -> None:
    import mlflow

    mlflow.set_tracking_uri(uri)
    if mlflow.get_experiment_by_name(experiment) is None:
        mlflow.create_experiment(experiment, artifact_location=_artifact_location(uri))
    mlflow.set_experiment(experiment)
    with mlflow.start_run(run_name=run_name):
        mlflow.log_params(params)
        mlflow.log_metrics({key: float(value) for key, value in values.items() if value == value})
        for artifact in artifacts:
            mlflow.log_artifact(str(artifact))


def train_zone(
    dataset: pd.DataFrame,
    zone_id: str,
    models_dir: Path,
    mlflow_uri: str | None = None,
    experiment: str = "stress_hydrique",
    scenario: str = "A",
) -> dict:
    cfg = SCENARIOS[scenario]
    target, persistence, suffix = cfg["target"], cfg["persistence"], cfg["suffix"]
    models_dir.mkdir(parents=True, exist_ok=True)
    mlflow_uri = mlflow_uri or os.environ.get("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    usable = dataset.dropna(subset=FEATURES + [target])
    train, valid, test = (usable[usable["split"] == split] for split in ("train", "valid", "test"))
    if min(len(train), len(valid), len(test)) < 10:
        raise ValueError(f"{zone_id} : trop peu de lignes (train={len(train)}, valid={len(valid)}, test={len(test)})")
    report = {
        "zone_id": zone_id,
        "scenario": scenario,
        "target": target,
        "n_train": len(train),
        "n_valid": len(valid),
        "n_test": len(test),
        "candidates": {},
    }
    for name, model in candidate_models().items():
        model.fit(train[FEATURES], train[target])
        values = _eval(valid[target], model.predict(valid[FEATURES]), valid[persistence])
        report["candidates"][name] = values
        _log_mlflow(
            mlflow_uri,
            experiment,
            f"{zone_id}-{scenario}-{name}-valid",
            {"zone": zone_id, "scenario": scenario, "model": name, "stage": "valid"},
            {f"valid_{key}": value for key, value in values.items()},
            [],
        )
    best_name = min(report["candidates"], key=lambda name: report["candidates"][name]["rmse"])
    final = candidate_models()[best_name]
    train_valid = pd.concat([train, valid])
    final.fit(train_valid[FEATURES], train_valid[target])
    test_pred = final.predict(test[FEATURES])
    report["best_model"] = best_name
    report["test"] = _eval(test[target], test_pred, test[persistence])
    threshold = float(-train[target].std())
    report["event_threshold"] = threshold
    report["test_events"] = metrics.event_scores(test[target], test_pred, threshold)
    report["beats_persistence_on_test"] = bool(report["test"]["skill_vs_persistence"] > 0)
    report["promotion"] = decide_promotion(report)
    importance = permutation_importance(final, valid[FEATURES], valid[target], n_repeats=20, random_state=SEED)
    report["feature_importance"] = dict(
        sorted(
            zip(FEATURES, map(float, importance.importances_mean), strict=True),
            key=lambda item: -item[1],
        )
    )
    full = dataset.copy()
    full["y_pred"] = np.nan
    usable_features = full[FEATURES].notna().all(axis=1)
    full.loc[usable_features, "y_pred"] = final.predict(full.loc[usable_features, FEATURES])
    forecast = full[
        [
            "date",
            "target_date",
            "zone_id",
            "split",
            target,
            "y_pred",
            persistence,
        ]
    ].rename(columns={target: "y_true", persistence: "y_persistence"})
    model_path = models_dir / f"{zone_id}{suffix}_best.joblib"
    metrics_path = models_dir / f"{zone_id}{suffix}_metrics.json"
    forecast_path = models_dir / f"{zone_id}{suffix}_forecast.parquet"
    joblib.dump({"model": final, "features": FEATURES, "name": best_name, "scenario": scenario}, model_path)
    metrics_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    forecast.to_parquet(forecast_path, index=False)
    _log_mlflow(
        mlflow_uri,
        experiment,
        f"{zone_id}-{scenario}-{best_name}-final",
        {"zone": zone_id, "scenario": scenario, "model": best_name, "stage": "final"},
        {f"test_{key}": value for key, value in report["test"].items()},
        [model_path, metrics_path],
    )
    return report
