"""Exécution des règles et écriture du rapport de qualité JSON/Markdown."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import rules


def _read(silver_dir: Path, name: str) -> pd.DataFrame | None:
    path = silver_dir / f"{name}.parquet"
    return pd.read_parquet(path) if path.exists() else None


def run_quality(silver_dir: Path) -> list[rules.RuleResult]:
    results: list[rules.RuleResult] = []
    weather, modis = _read(silver_dir, "weather_daily"), _read(silver_dir, "modis_points")
    stations, national = _read(silver_dir, "rain_stations_daily"), _read(silver_dir, "national_yield")
    if weather is not None:
        results += rules.check_weather(weather)
    if modis is not None:
        results += rules.check_modis(modis)
    if stations is not None:
        results += rules.check_rain_stations(stations)
    if national is not None:
        results += rules.check_yields(national, _read(silver_dir, "yield_reconciliation"))
    return results


def summarize(results: list[rules.RuleResult]) -> dict:
    failed = [result for result in results if not result.passed]
    return {
        "total": len(results),
        "passed": len(results) - len(failed),
        "failed_critical": sum(result.severity == "critical" for result in failed),
        "failed_warning": sum(result.severity == "warning" for result in failed),
    }


def has_critical_failure(results: list[rules.RuleResult]) -> bool:
    return any(result.severity == "critical" and not result.passed for result in results)


def write_report(results: list[rules.RuleResult], reports_dir: Path) -> tuple[Path, Path]:
    reports_dir.mkdir(parents=True, exist_ok=True)
    payload = {"summary": summarize(results), "rules": [result.to_dict() for result in results]}
    json_path = reports_dir / "quality_report.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = payload["summary"]
    lines = [
        "# Rapport de qualité des données",
        "",
        f"- Règles exécutées : {summary['total']}",
        f"- Réussies : {summary['passed']}",
        f"- Échecs critiques : {summary['failed_critical']}",
        f"- Avertissements : {summary['failed_warning']}",
        "",
        "## Règles en échec",
        "",
        "| Gravité | Jeu de données | Règle | Valeur | Seuil | Détail |",
        "|---|---|---|---|---|---|",
    ]
    for result in results:
        if not result.passed:
            line = (
                f"| {result.severity} | {result.dataset} | {result.rule} | "
                f"{result.value} | {result.threshold} | {result.detail} |"
            )
            lines.append(line)
    md_path = reports_dir / "quality_report.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, md_path
