"""Mode démonstration hors ligne à partir des fichiers de tests réels."""

from __future__ import annotations

import shutil
from pathlib import Path

FIXTURE_MAP = {
    "POWER_Point_Daily_20000101_20241231_030d40N_009d60W_LST.csv": "nasa_power/souss_massa.csv",
    "open-meteo-30.33N9.60W5m.csv": "open_meteo/souss_massa.csv",
    "modis_tour2_souss3_chaouia1.csv": "modis/modis_tour2_souss3_chaouia1-results.csv",
    "20230714-production-vegetale-2010-2022.xlsx": "data_gov_ma/production_vegetale.xlsx",
    "indicateurs-sectoriels-agriculture-peche.xlsx": "data_gov_ma/indicateurs.xlsx",
}
STATION_FILES = [
    "pj_abhsmd-_agadir-70131-_-abhsm-2021-2022.xlsx",
    "pj_abhsmd-_agadir-70131-_-abhsmd-ex-drh-agadir-2009.xlsx",
    "pj-ait-melloul-6235-_-aitmelloul-2011.xlsx",
    "pj_barrage-y_b_tachfine_78900-_-b_y_t_tachfine-2020-2021.xlsx",
]


def stage_fixtures(raw_dir: str | Path, fixtures_dir: str | Path) -> list[Path]:
    """Copie les fixtures présentes vers les emplacements de la zone brute."""
    raw_dir, fixtures_dir = Path(raw_dir), Path(fixtures_dir)
    copied = []
    for src_name, relative_path in FIXTURE_MAP.items():
        source = fixtures_dir / src_name
        if not source.exists():
            continue
        destination = raw_dir / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source, destination)
        copied.append(destination)
    for name in STATION_FILES:
        source = fixtures_dir / name
        if not source.exists():
            continue
        destination = raw_dir / "stations" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source, destination)
        copied.append(destination)
    return copied
