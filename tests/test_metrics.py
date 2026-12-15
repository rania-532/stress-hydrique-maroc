import numpy as np
import pytest

from stress_hydrique.ml import metrics


def test_rmse_mae():
    assert metrics.rmse([0, 0], [3, 4]) == pytest.approx(np.sqrt(12.5))
    assert metrics.mae([0, 0], [3, 4]) == 3.5


def test_skill_score():
    assert metrics.skill_score(0.5, 1.0) == 0.5
    assert metrics.skill_score(1.0, 1.0) == 0.0
    assert metrics.skill_score(2.0, 1.0) < 0


def test_event_scores():
    assert metrics.event_scores([-2, -2, 0, 0], [-2, 0, 0, 0], threshold=-1) == {
        "events": 2,
        "precision": 1.0,
        "recall": 0.5,
    }
