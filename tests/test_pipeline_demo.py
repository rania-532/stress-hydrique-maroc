"""Vérifie la présence des points d'entrée de démonstration du Sprint 4."""

from pathlib import Path


def test_sprint4_delivery_files_exist():
    root = Path(__file__).parents[1]
    expected = [
        root / "scripts" / "demo_offline.sh",
        root / "scripts" / "smoke_test.sh",
        root / "docker-compose.yml",
        root / "Dockerfile.api",
        root / "frontend" / "package.json",
        root / "docs" / "runbook.md",
    ]
    assert all(path.exists() for path in expected)
