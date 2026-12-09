"""Zone brute : conservation fidèle des données reçues et de leur provenance."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

import pandas as pd

from ..config import data_dir


def sha256_of(content: bytes) -> str:
    """Calcule l'empreinte SHA-256 d'un contenu binaire."""
    return hashlib.sha256(content).hexdigest()


def write_bronze(
    source: str,
    filename: str,
    content: bytes | str | dict,
    meta: dict | None = None,
    base_dir: Path | None = None,
) -> Path:
    """Écrit un fichier brut et son sidecar de provenance."""
    if isinstance(content, dict):
        content = json.dumps(content, ensure_ascii=False)
    raw = content.encode("utf-8") if isinstance(content, str) else content
    folder = (base_dir or data_dir() / "raw") / source
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    path.write_bytes(raw)
    sidecar = {
        "source": source,
        "filename": filename,
        "sha256": sha256_of(raw),
        "bytes": len(raw),
        "fetched_at": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
        **(meta or {}),
    }
    Path(f"{path}.meta.json").write_text(json.dumps(sidecar, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def incremental_start(existing_dates: pd.Series | None, default_start: str, overlap_days: int = 7) -> str:
    """Retourne la dernière date connue moins le recouvrement demandé."""
    if existing_dates is None or len(existing_dates) == 0:
        return default_start
    last = pd.to_datetime(existing_dates).max()
    return (last - pd.Timedelta(days=overlap_days)).strftime("%Y-%m-%d")
