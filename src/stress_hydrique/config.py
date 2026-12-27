"""Chargement de la configuration : zones, sources, périodes et chemins."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from dotenv import load_dotenv


def load_environment() -> None:
    """Charge le fichier `.env` pour les commandes locales, sans modifier les imports."""
    load_dotenv()


def project_root() -> Path:
    """Racine du projet (dossier qui contient config/). Surchargeable avec PROJECT_ROOT."""
    return Path(os.environ.get("PROJECT_ROOT", Path.cwd()))


def data_dir() -> Path:
    return Path(os.environ.get("DATA_DIR", project_root() / "data"))


def models_dir() -> Path:
    return Path(os.environ.get("MODELS_DIR", project_root() / "models"))


def reports_dir() -> Path:
    return Path(os.environ.get("REPORTS_DIR", project_root() / "reports"))


@dataclass(frozen=True)
class Point:
    id: str
    lat: float
    lon: float
    role: str = "principal"


@dataclass(frozen=True)
class Zone:
    id: str
    name: str
    role: str
    status: str
    points: tuple[Point, ...] = field(default_factory=tuple)

    def weather_point(self) -> tuple[float, float]:
        """Point météo de la zone : centre des points. NASA POWER a une maille d'environ 50 km,
        donc un seul point par zone suffit."""
        if not self.points:
            raise ValueError(f"La zone {self.id} n'a aucun point")
        lat = sum(p.lat for p in self.points) / len(self.points)
        lon = sum(p.lon for p in self.points) / len(self.points)
        return round(lat, 4), round(lon, 4)


def _load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_config(path: Path | None = None) -> dict:
    path = path or Path(os.environ.get("ZONES_FILE", project_root() / "config" / "zones.yaml"))
    return _load_yaml(path)


def load_zones(path: Path | None = None, status: str | None = None) -> dict[str, Zone]:
    """Retourne les zones indexées par identifiant. status='noyau' filtre les zones du noyau."""
    cfg = load_config(path)
    zones: dict[str, Zone] = {}
    for zid, z in cfg["zones"].items():
        if status and z.get("status") != status:
            continue
        points = tuple(Point(**p) for p in z.get("points") or [])
        zones[zid] = Zone(id=zid, name=z["name"], role=z["role"], status=z["status"], points=points)
    return zones


def load_periods(path: Path | None = None) -> dict:
    return load_config(path)["periods"]


def load_sources(path: Path | None = None) -> list[dict]:
    path = path or Path(os.environ.get("SOURCES_FILE", project_root() / "config" / "sources.yaml"))
    return _load_yaml(path)["sources"]


def load_station_map(path: Path | None = None) -> dict[int, str]:
    """Rattachement station -> zone (hypothèse documentée dans config/zones.yaml)."""
    return {int(k): v for k, v in (load_config(path).get("stations") or {}).items()}
