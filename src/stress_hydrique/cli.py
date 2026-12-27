"""Ligne de commande : ``python -m stress_hydrique <commande>``."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import pandas as pd

from . import config

log = logging.getLogger("stress_hydrique")


def cmd_ingest_weather(args) -> int:
    from .ingestion import bronze, nasa_power, open_meteo

    fetch = nasa_power.fetch_raw if args.source == "nasa_power" else open_meteo.fetch_raw
    for zone in config.load_zones(status="noyau").values():
        if args.zone and zone.id != args.zone:
            continue
        lat, lon = zone.weather_point()
        payload = fetch(lat, lon, args.start, args.end)
        path = bronze.write_bronze(
            args.source,
            f"{zone.id}.json",
            payload,
            {"zone": zone.id, "lat": lat, "lon": lon, "start": args.start, "end": args.end},
            base_dir=config.data_dir() / "raw",
        )
        log.info("Zone %s -> %s", zone.id, path)
    return 0


def cmd_ingest_modis(args) -> int:
    from .ingestion import appeears

    config.load_environment()
    points = [
        {"id": p.id, "category": z.id, "latitude": p.lat, "longitude": p.lon}
        for z in config.load_zones(status="noyau").values()
        for p in z.points
    ]
    client = appeears.AppEEARSClient()
    client.login()
    task_id = client.submit(appeears.build_point_task(args.name, points, args.start, args.end))
    log.info("Tâche envoyée : %s", task_id)
    client.wait(task_id)
    out = client.download_results_csv(task_id, config.data_dir() / "raw" / "modis")
    log.info("Résultats : %s", out)
    return 0


def cmd_build_silver(args) -> int:
    from .transform import silver

    counts = silver.build_all_silver(
        config.data_dir() / "raw", config.data_dir() / "silver", config.data_dir() / "quarantine", config.load_zones()
    )
    print(json.dumps(counts, indent=2))
    return 0


def cmd_quality(args) -> int:
    from .quality.report import has_critical_failure, run_quality, summarize, write_report

    results = run_quality(config.data_dir() / "silver")
    json_path, md_path = write_report(results, config.reports_dir())
    print(json.dumps(summarize(results)), "->", json_path, md_path)
    return 1 if has_critical_failure(results) else 0


def cmd_stage_demo(args) -> int:
    from .demo import stage_fixtures

    stage_fixtures(config.data_dir() / "raw", args.fixtures)
    return 0


def cmd_build_gold(args) -> int:
    from .transform import gold

    counts = gold.build_all_gold(
        config.data_dir() / "silver",
        config.data_dir() / "gold",
        config.load_periods(),
        config.load_zones(),
        args.source,
    )
    print(json.dumps(counts, indent=2))
    return 0


def cmd_train(args) -> int:
    from .ml.train import train_zone

    reports = {}
    gold_dir = config.data_dir() / "gold" / args.source
    if not gold_dir.exists():
        gold_dir = config.data_dir() / "gold"
    models_dir = config.models_dir() if args.source == "open_meteo" else config.models_dir() / args.source
    zones = [args.zone] if args.zone else [zone.id for zone in config.load_zones(status="noyau").values()]
    for zone_id in zones:
        path = gold_dir / f"{zone_id}_dataset.parquet"
        if not path.exists():
            continue
        reports[zone_id] = train_zone(pd.read_parquet(path), zone_id, models_dir, scenario=args.scenario)
    print(json.dumps(reports, ensure_ascii=False, indent=2, default=str))
    return 0


def cmd_drift(args) -> int:
    from .monitoring.drift import drift_report
    from .transform.gold import FEATURES

    reports = {}
    for zone in config.load_zones(status="noyau").values():
        path = config.data_dir() / "gold" / f"{zone.id}_dataset.parquet"
        if not path.exists():
            continue
        dataset = pd.read_parquet(path)
        reference = dataset[dataset["split"] == "train"]
        current = dataset[dataset["split"].isin(["test", "future"])]
        report = drift_report(reference, current, FEATURES)
        output = config.reports_dir() / f"drift_{zone.id}.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report.to_json(orient="records", indent=2), encoding="utf-8")
        reports[zone.id] = report.to_dict(orient="records")
    print(json.dumps(reports, ensure_ascii=False, indent=2, default=str))
    return 0


def cmd_demo(args) -> int:
    args.fixtures = args.fixtures or config.project_root() / "tests" / "fixtures"
    cmd_stage_demo(args)
    cmd_build_silver(args)
    if cmd_quality(args) != 0:
        return 1
    cmd_build_gold(argparse.Namespace(source="open_meteo"))
    for scenario in ("A", "B"):
        cmd_train(argparse.Namespace(zone=None, scenario=scenario, source="open_meteo"))
    return cmd_drift(args)


def cmd_serve(args) -> int:
    import uvicorn

    uvicorn.run("stress_hydrique.api.main:app", host=args.host, port=args.port)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="stress_hydrique", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    weather = sub.add_parser("ingest-weather", help="Télécharger la météo")
    weather.add_argument("--source", choices=["nasa_power", "open_meteo"], required=True)
    weather.add_argument("--start", default="2000-01-01")
    weather.add_argument("--end", required=True)
    weather.add_argument("--zone")
    weather.set_defaults(func=cmd_ingest_weather)
    modis = sub.add_parser("ingest-modis", help="Envoyer une tâche AppEEARS")
    modis.add_argument("--name", default="ndvi_zones_noyau")
    modis.add_argument("--start", default="2000-02-18")
    modis.add_argument("--end", required=True)
    modis.set_defaults(func=cmd_ingest_modis)
    sub.add_parser("build-silver", help="Zone brute -> couche propre").set_defaults(func=cmd_build_silver)
    sub.add_parser("quality", help="Règles de qualité + rapport").set_defaults(func=cmd_quality)
    stage = sub.add_parser("stage-demo", help="Copier les fichiers de tests dans la zone brute")
    stage.add_argument("--fixtures", type=Path, default=None)
    stage.set_defaults(func=cmd_stage_demo)
    gold_parser = sub.add_parser("build-gold", help="Construire le jeu de données mensuel")
    gold_parser.add_argument("--source", choices=["open_meteo", "nasa_power"], default="open_meteo")
    gold_parser.set_defaults(func=cmd_build_gold)
    train = sub.add_parser("train", help="Entraîner et comparer un modèle")
    train.add_argument("--zone")
    train.add_argument("--scenario", choices=["A", "B"], default="A")
    train.add_argument("--source", choices=["open_meteo", "nasa_power"], default="open_meteo")
    train.set_defaults(func=cmd_train)
    sub.add_parser("drift", help="Calculer la dérive des variables").set_defaults(func=cmd_drift)
    demo = sub.add_parser("demo", help="Démonstration hors ligne")
    demo.add_argument("--fixtures", type=Path, default=None)
    demo.set_defaults(func=cmd_demo)
    serve = sub.add_parser("serve", help="Lancer l'API")
    serve.add_argument("--host", default="0.0.0.0")
    serve.add_argument("--port", type=int, default=8000)
    serve.set_defaults(func=cmd_serve)
    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s : %(message)s")
    args = build_parser().parse_args(argv)
    if args.command == "stage-demo" and args.fixtures is None:
        args.fixtures = config.project_root() / "tests" / "fixtures"
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
