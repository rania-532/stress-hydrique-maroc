# Résultats Sprint 4

Les résultats ci-dessous ont été observés après l'entraînement local des 5 zones noyau,
des 2 sources météo et des 2 scénarios. Les fichiers `models/*_metrics.json` constituent
la preuve détaillée.

| Zone | Scénario | Source météo | Modèle promu | RMSE test | MAE test | Skill persistance | Skill climatologie |
|---|---|---|---|---:|---:|---:|---:|
| chaouia_settat | A | NASA POWER | random_forest | 0.0706 | 0.0434 | 0.2038 | 0.4110 |
| chaouia_settat | B | NASA POWER | ridge | 0.8773 | 0.6818 | 0.2643 | 0.3531 |
| doukkala | A | NASA POWER | random_forest | 0.0616 | 0.0498 | 0.0019 | 0.3981 |
| doukkala | B | NASA POWER | ridge | 0.7942 | 0.6091 | 0.2574 | 0.3332 |
| haouz | A | NASA POWER | ridge | 0.0416 | 0.0287 | 0.1061 | 0.2733 |
| haouz | B | NASA POWER | random_forest | 0.9603 | 0.7167 | 0.2328 | 0.3303 |
| saiss_meknes | A | NASA POWER | ridge | 0.0701 | 0.0491 | 0.1840 | 0.2816 |
| saiss_meknes | B | NASA POWER | ridge | 0.8292 | 0.6616 | 0.2339 | 0.3390 |
| souss_massa | A | NASA POWER | random_forest | 0.0596 | 0.0413 | 0.1907 | 0.0846 |
| souss_massa | B | NASA POWER | hist_gradient_boosting | 0.7608 | 0.6240 | 0.2083 | 0.2434 |
| chaouia_settat | A | Open-Meteo | random_forest | 0.0672 | 0.0430 | 0.2417 | 0.4390 |
| chaouia_settat | B | Open-Meteo | random_forest | 0.7062 | 0.5618 | 0.1956 | 0.3129 |
| doukkala | A | Open-Meteo | random_forest | 0.0634 | 0.0518 | -0.0265 | 0.3810 |
| doukkala | B | Open-Meteo | ridge | 0.7263 | 0.5997 | 0.2319 | 0.3276 |
| haouz | A | Open-Meteo | ridge | 0.0400 | 0.0273 | 0.1408 | 0.3015 |
| haouz | B | Open-Meteo | random_forest | 0.7574 | 0.6125 | 0.2993 | 0.5237 |
| saiss_meknes | A | Open-Meteo | ridge | 0.0711 | 0.0481 | 0.1722 | 0.2711 |
| saiss_meknes | B | Open-Meteo | hist_gradient_boosting | 0.9235 | 0.7531 | 0.1466 | 0.2620 |
| souss_massa | A | Open-Meteo | random_forest | 0.0638 | 0.0452 | 0.1333 | 0.0198 |
| souss_massa | B | Open-Meteo | hist_gradient_boosting | 0.7903 | 0.6467 | 0.0912 | 0.0174 |

La promotion est refusée si le modèle ne bat pas simultanément la persistance et la climatologie sur validation et test. Dans les résultats observés, Open-Meteo/Doukkala/scénario A est donc refusé car son skill test contre la persistance vaut -0.0265. Les alertes de dérive sont dans `reports/`.
