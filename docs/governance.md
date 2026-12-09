# Gouvernance des données

## Registre des sources

Le registre de référence est `config/sources.yaml`. Toute nouvelle source doit y être ajoutée avec son propriétaire, son URL, sa licence, son mode d'accès et sa période réellement vérifiée.

## Règles de qualité

Les règles sont implémentées dans `src/stress_hydrique/quality/rules.py` et exécutées par `python -m stress_hydrique quality`.

- Météo : complétude, doublons, précipitations entre 0 et 500 mm, température moyenne entre -20 et 55 °C.
- MODIS : unicité point-date, NDVI entre -0,2 et 1, qualité minimale et drapeaux eau.
- Pluviomètres : pluie non négative, codes connus, jours valides par année hydrologique, coordonnées.
- Rendements : plage de rendement et rapprochement avec les indicateurs lorsqu'ils sont disponibles.

Les échecs critiques arrêtent le pipeline. Les avertissements sont conservés dans le rapport et ne sont jamais masqués.

## Quarantaine et lignage

Les lignes inexploitables sont écrites dans `data/quarantine/`. Chaque fichier brut possède un sidecar `*.meta.json` avec la source, l'empreinte SHA-256, la date de collecte et les paramètres utilisés.

```text
NASA POWER / Open-Meteo -> raw/<source> -> silver/weather_daily
AppEEARS MODIS          -> raw/modis   -> silver/modis_points
data.gov.ma             -> raw/stations -> silver/rain_stations_daily
Silver                  -> gold/<zone>_dataset.parquet
```

## Licences et catalogue

Les licences déclarées dans `config/sources.yaml` doivent être relues avant toute publication. Unity Catalog et OpenMetadata restent des options de catalogue documentées, non activées dans cet environnement.
