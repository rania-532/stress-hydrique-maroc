"""Fixtures partagées. Les fichiers réels de test sont dans tests/fixtures/."""

import os
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture(scope="session")
def rain_files(fixtures_dir) -> dict[str, Path]:
    return {
        "agadir_2021": fixtures_dir / "pj_abhsmd-_agadir-70131-_-abhsm-2021-2022.xlsx",
        "agadir_2009": fixtures_dir / "pj_abhsmd-_agadir-70131-_-abhsmd-ex-drh-agadir-2009.xlsx",
        "agadir_1986": fixtures_dir / "pj_abhsmd-_agadir-70131-_-abhsmd-ex-drh-agadir-1986.xlsx",
        "tachfine_2020": fixtures_dir / "pj_barrage-y_b_tachfine_78900-_-b_y_t_tachfine-2020-2021.xlsx",
        "ait_melloul_2011": fixtures_dir / "pj-ait-melloul-6235-_-aitmelloul-2011.xlsx",
    }


@pytest.fixture(scope="session")
def silver_env(tmp_path_factory, fixtures_dir):
    """Zone brute (fichiers réels) -> couche propre, dans un dossier temporaire."""
    from stress_hydrique.config import load_zones
    from stress_hydrique.demo import stage_fixtures
    from stress_hydrique.transform import silver

    base = tmp_path_factory.mktemp("silver_env")
    raw, sil, quarantine = base / "raw", base / "silver", base / "quarantine"
    stage_fixtures(raw, fixtures_dir)
    counts = silver.build_all_silver(raw, sil, quarantine, load_zones())
    return {"base": base, "raw": raw, "silver": sil, "quarantine": quarantine, "counts": counts}


@pytest.fixture(scope="session")
def gold_dataset(silver_env):
    """Jeu de données mensuel de la zone Souss-Massa (scénarios A et B)."""
    import pandas as pd

    from stress_hydrique.config import load_periods
    from stress_hydrique.transform.gold import build_zone_dataset

    modis = pd.read_parquet(silver_env["silver"] / "modis_points.parquet")
    weather = pd.read_parquet(silver_env["silver"] / "weather_daily.parquet")
    return build_zone_dataset(modis, weather, "souss_massa", load_periods())


@pytest.fixture(scope="session")
def demo_env(tmp_path_factory, fixtures_dir):
    """Exécute le pipeline complet hors ligne (CLI `demo`) dans un dossier temporaire."""
    from stress_hydrique import cli

    base = tmp_path_factory.mktemp("demo")
    env = {
        "DATA_DIR": str(base / "data"),
        "MODELS_DIR": str(base / "models"),
        "REPORTS_DIR": str(base / "reports"),
        "MLFLOW_TRACKING_URI": f"sqlite:///{base}/mlflow.db",
    }
    os.environ.update(env)
    code = cli.main(["demo", "--fixtures", str(fixtures_dir)])
    yield {"base": base, "code": code}
    for key in env:
        os.environ.pop(key, None)
