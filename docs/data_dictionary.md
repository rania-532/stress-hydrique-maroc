# Dictionnaire de données

## Couche propre (`data/silver`)

| Table | Colonnes | Description |
|---|---|---|
| `weather_daily` | `zone_id`, `source` | Zone et source météo (`nasa_power` ou `open_meteo`) |
| `weather_daily` | `date` | Jour de mesure |
| `weather_daily` | `precip_mm` | Pluie en millimètres, NaN si manquante |
| `weather_daily` | `tmean_c`, `tmax_c`, `tmin_c` | Températures en degrés Celsius |
| `modis_points` | `point_id`, `zone_id` | Point MODIS et zone rattachée |
| `modis_points` | `lat`, `lon`, `date` | Coordonnées et début du composite de 16 jours |
| `modis_points` | `ndvi`, `evi` | Indices de végétation |
| `modis_points` | `good`, `water` | Drapeaux de qualité et d'eau |
| `rain_stations_daily` | `station_id`, `station_name` | Station pluviométrique |
| `rain_stations_daily` | `hydro_year` | Année de début de l'année hydrologique |
| `rain_stations_daily` | `rain_mm`, `flag` | Pluie et statut (`ok`, `trace`, `missing`) |
| `national_yield` | `campagne`, `hydro_year` | Campagne agricole |
| `national_yield` | `rdt_t_ha`, `method` | Rendement national et méthode de calcul |

## Couche métier (`data/gold`)

La couche métier contient une ligne par mois et par zone. Elle comprend notamment `date`, `target_date`,
`split`, les cumuls de pluie, la température, la saison, le NDVI, la climatologie et la cible du modèle.
