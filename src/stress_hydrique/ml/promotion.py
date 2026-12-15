"""Règle de promotion : le modèle doit battre les références simples."""

from __future__ import annotations


def decide_promotion(report: dict, min_skill: float = 0.0) -> dict:
    best = report["candidates"][report["best_model"]]
    test = report["test"]
    checks = {
        "valid_vs_persistence": best["skill_vs_persistence"],
        "valid_vs_climatology": best["skill_vs_climatology"],
        "test_vs_persistence": test["skill_vs_persistence"],
        "test_vs_climatology": test["skill_vs_climatology"],
    }
    failed = [name for name, value in checks.items() if not value > min_skill]
    return {"promote": not failed, "checks": checks, "failed_checks": failed}
