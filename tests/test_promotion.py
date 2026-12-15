from stress_hydrique.ml.promotion import decide_promotion


def report(valid_p, valid_c, test_p, test_c):
    return {
        "best_model": "ridge",
        "candidates": {"ridge": {"skill_vs_persistence": valid_p, "skill_vs_climatology": valid_c}},
        "test": {"skill_vs_persistence": test_p, "skill_vs_climatology": test_c},
    }


def test_promoted_when_all_references_are_beaten():
    result = decide_promotion(report(0.2, 0.1, 0.1, 0.05))
    assert result["promote"] and result["failed_checks"] == []


def test_not_promoted_when_climatology_is_not_beaten_on_test():
    result = decide_promotion(report(0.2, 0.1, 0.1, -0.2))
    assert not result["promote"] and result["failed_checks"] == ["test_vs_climatology"]


def test_nan_skill_counts_as_failure():
    result = decide_promotion(report(float("nan"), 0.1, 0.1, 0.1))
    assert not result["promote"] and "valid_vs_persistence" in result["failed_checks"]
