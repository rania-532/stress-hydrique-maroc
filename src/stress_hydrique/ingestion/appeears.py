"""Client AppEEARS NASA pour extraire les produits MODIS par point."""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path

import requests

log = logging.getLogger(__name__)
BASE_URL = "https://appeears.earthdatacloud.nasa.gov/api"
PRODUCT = "MOD13Q1.061"
LAYERS = [
    "_250m_16_days_NDVI",
    "_250m_16_days_EVI",
    "_250m_16_days_VI_Quality",
    "_250m_16_days_pixel_reliability",
]


class AppEEARSError(RuntimeError):
    """Erreur fonctionnelle du client AppEEARS."""


def to_appeears_date(iso_date: str) -> str:
    """Convertit une date ISO vers le format MM-JJ-AAAA d'AppEEARS."""
    year, month, day = iso_date.split("-")
    return f"{month}-{day}-{year}"


def build_point_task(
    name: str,
    points: list[dict],
    start: str,
    end: str,
    layers: list[str] | None = None,
    product: str = PRODUCT,
) -> dict:
    """Construit le JSON d'une tâche AppEEARS de type point."""
    for point in points:
        missing = {"id", "category", "latitude", "longitude"} - set(point)
        if missing:
            raise ValueError(f"Point incomplet, clés manquantes : {sorted(missing)}")
    return {
        "task_type": "point",
        "task_name": name,
        "params": {
            "dates": [{"startDate": to_appeears_date(start), "endDate": to_appeears_date(end)}],
            "layers": [{"product": product, "layer": layer} for layer in (layers or LAYERS)],
            "coordinates": points,
        },
    }


class AppEEARSClient:
    """Client synchrone pilotant le cycle asynchrone d'une tâche AppEEARS."""

    def __init__(
        self,
        username: str | None = None,
        password: str | None = None,
        session: requests.Session | None = None,
        base_url: str = BASE_URL,
    ):
        self.username = username or os.environ.get("EARTHDATA_USERNAME", "")
        self.password = password or os.environ.get("EARTHDATA_PASSWORD", "")
        self.session = session or requests.Session()
        self.base_url = base_url
        self.token: str | None = None

    def _headers(self) -> dict:
        if not self.token:
            raise AppEEARSError("Non connecté : appelez login() d'abord")
        return {"Authorization": f"Bearer {self.token}"}

    def login(self) -> None:
        if not (self.username and self.password):
            raise AppEEARSError("EARTHDATA_USERNAME / EARTHDATA_PASSWORD manquants (voir .env)")
        response = self.session.post(
            f"{self.base_url}/login", auth=(self.username, self.password), timeout=60
        )
        response.raise_for_status()
        self.token = response.json()["token"]

    def submit(self, task: dict) -> str:
        response = self.session.post(
            f"{self.base_url}/task", json=task, headers=self._headers(), timeout=60
        )
        response.raise_for_status()
        return response.json()["task_id"]

    def status(self, task_id: str) -> str:
        response = self.session.get(
            f"{self.base_url}/task/{task_id}", headers=self._headers(), timeout=60
        )
        response.raise_for_status()
        return response.json().get("status", "unknown")

    def wait(self, task_id: str, poll_seconds: int = 30, timeout_seconds: int = 3600) -> None:
        """Attend la fin de la tâche et lève une erreur en cas d'échec ou de délai."""
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            state = self.status(task_id)
            log.info("Tâche %s : %s", task_id, state)
            if state == "done":
                return
            if state in {"error", "deleted"}:
                raise AppEEARSError(f"Tâche {task_id} en échec : {state}")
            time.sleep(poll_seconds)
        raise AppEEARSError(f"Délai dépassé pour la tâche {task_id}")

    def download_results_csv(self, task_id: str, dest_dir: str | Path) -> Path:
        """Télécharge le fichier ``*-results.csv`` de la tâche terminée."""
        bundle = self.session.get(
            f"{self.base_url}/bundle/{task_id}", headers=self._headers(), timeout=60
        )
        bundle.raise_for_status()
        files = bundle.json().get("files", [])
        target = next((item for item in files if item["file_name"].endswith("-results.csv")), None)
        if target is None:
            raise AppEEARSError("Aucun fichier '-results.csv' dans le bundle")
        dest = Path(dest_dir)
        dest.mkdir(parents=True, exist_ok=True)
        out = dest / Path(target["file_name"]).name
        response = self.session.get(
            f"{self.base_url}/bundle/{task_id}/{target['file_id']}",
            headers=self._headers(),
            timeout=300,
            stream=True,
        )
        response.raise_for_status()
        with out.open("wb") as fh:
            for chunk in response.iter_content(chunk_size=1 << 20):
                fh.write(chunk)
        return out
