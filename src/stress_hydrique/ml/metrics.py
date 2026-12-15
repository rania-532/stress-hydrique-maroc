"""Mesures d'évaluation et détection des épisodes de stress."""

from __future__ import annotations

import numpy as np


def rmse(y_true, y_pred) -> float:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def mae(y_true, y_pred) -> float:
    return float(np.mean(np.abs(np.asarray(y_true, float) - np.asarray(y_pred, float))))


def skill_score(rmse_model: float, rmse_reference: float) -> float:
    return float(1 - rmse_model / rmse_reference) if rmse_reference > 0 else float("nan")


def event_scores(y_true, y_pred, threshold: float) -> dict:
    true_events, predicted_events = np.asarray(y_true) < threshold, np.asarray(y_pred) < threshold
    true_positive = int(np.sum(true_events & predicted_events))
    return {
        "events": int(true_events.sum()),
        "precision": float(true_positive / predicted_events.sum()) if predicted_events.sum() else float("nan"),
        "recall": float(true_positive / true_events.sum()) if true_events.sum() else float("nan"),
    }
