# Journal de collecte Sprint 3

Ce document distingue les résultats réellement observés des éléments encore à compléter.

## Résultats observés

| Source | Résultat observé | Preuve ou incident |
|---|---|---|
| NASA POWER | Cinq zones, `2000-01-01` → `2026-12-09`, 9 840 lignes par zone | `data/silver/weather_daily.parquet` |
| Open-Meteo/ERA5 | Cinq zones, `2000-01-01` → `2026-12-09`, 9 840 lignes par zone | `data/silver/weather_daily.parquet` |
| AppEEARS MODIS | Cinq zones, `2000-02-18` → `2026-11-17` | attente Airflow dépassée, export terminé ensuite |
| Pluviomètres | `2009-09-01` → `2022-08-31`, 1 461 lignes | `data/silver/rain_stations_daily.parquet` |

## Volumes observés après construction Silver

- `weather_daily.parquet` : 98 400 lignes, soit 5 zones × 2 sources × 9 840 dates.
- `modis_points.parquet` : 4 928 lignes ; Chaouia, Saïss et Souss-Massa : 1 232 chacune ; Haouz et Doukkala : 616 chacune.
- `rain_stations_daily.parquet` : 1 461 lignes.
- `data/quarantine/` : aucune ligne rejetée observée, hors `.gitkeep`.

## Incidents et contrôles

La tâche AppEEARS a dépassé le délai d'attente local d'Airflow après environ une heure, mais l'export distant a ensuite été terminé et téléchargé. Le fichier ZIP a été intégré dans Bronze avec son empreinte SHA-256. Le contrôle qualité a produit 0 échec critique et 3 avertissements documentés.
