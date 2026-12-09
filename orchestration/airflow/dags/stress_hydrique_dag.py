"""DAG Airflow mensuel du pipeline Stress hydrique."""

from __future__ import annotations

import datetime as dt

try:
    from airflow.sdk import dag, task
except ImportError:
    from airflow.decorators import dag, task

DEFAULT_ARGS = {"owner": "equipe-pfa", "retries": 2, "retry_delay": dt.timedelta(minutes=10)}


@dag(
    dag_id="stress_hydrique_mensuel",
    description="Collecte, qualité, jeu de données et modèle par zone",
    schedule="0 6 5 * *",
    start_date=dt.datetime(2026, 1, 1),
    catchup=False,
    default_args=DEFAULT_ARGS,
    tags=["stress-hydrique"],
)
def stress_hydrique_mensuel():
    @task
    def ingest_weather(source: str) -> str:
        from stress_hydrique import cli

        cli.main(["ingest-weather", "--source", source, "--end", dt.date.today().isoformat()])
        return source

    @task
    def ingest_modis() -> str:
        from stress_hydrique import cli

        cli.main(["ingest-modis", "--end", dt.date.today().isoformat()])
        return "modis"

    @task
    def build_silver() -> None:
        from stress_hydrique import cli

        cli.main(["build-silver"])

    @task
    def quality() -> None:
        from stress_hydrique import cli

        if cli.main(["quality"]) != 0:
            raise RuntimeError("Échec critique de qualité : arrêt du pipeline")

    @task
    def build_gold_and_train() -> None:
        from stress_hydrique import cli

        cli.main(["build-gold"])
        cli.main(["train"])
        cli.main(["drift"])

    weather = [
        ingest_weather.override(task_id="ingest_nasa_power")("nasa_power"),
        ingest_weather.override(task_id="ingest_open_meteo")("open_meteo"),
    ]
    silver = build_silver()
    weather >> silver
    ingest_modis() >> silver
    silver >> quality() >> build_gold_and_train()


stress_hydrique_mensuel()
