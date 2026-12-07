"""Client du portail marocain de données ouvertes basé sur CKAN."""

from __future__ import annotations

from pathlib import Path

from . import http

API_BASE = "https://data.gov.ma/data/api/3/action"


def list_resources(dataset_id: str, api_base: str = API_BASE, session=None) -> list[dict]:
    """Retourne les ressources disponibles pour un jeu de données CKAN."""
    payload = http.get(f"{api_base}/package_show", {"id": dataset_id}, session=session).json()
    if not payload.get("success"):
        raise RuntimeError(f"CKAN a répondu success=false pour {dataset_id}")
    return [
        {
            "id": resource["id"],
            "name": resource.get("name", ""),
            "format": resource.get("format", ""),
            "url": resource["url"],
        }
        for resource in payload["result"]["resources"]
    ]


def download(url: str, dest: str | Path, session=None) -> Path:
    """Télécharge une ressource CKAN vers le chemin demandé."""
    destination = Path(dest)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(http.get(url, session=session, timeout=300).content)
    return destination
