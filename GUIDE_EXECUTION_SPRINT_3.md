# Guide d'exécution — Sprint 3

## A. Présentation

Ce sprint ajoute les contrôles qualité, le rapport de qualité, le biais des sources de pluie, le SPI et le jeu de données Gold mensuel sans fuite du futur.

Technologies : Python, pandas, NumPy, SciPy, Parquet, pytest, Ruff et la CLI `python -m stress_hydrique`.

## B. Prérequis

- WSL Ubuntu avec Python et un environnement virtuel activé.
- Dépendances du projet installées, notamment `scipy`, `pytest` et `ruff`.
- Les données Silver déjà produites dans `data/silver/`.
- Aucun service Airflow n'est nécessaire pour la validation locale de ce sprint.

Dans WSL :

```bash
cd /mnt/c/Users/joy/Desktop/stress-hydrique-maroc
source /home/joy/airflow-sprint2/.venv/bin/activate
export PROJECT_ROOT=/mnt/c/Users/joy/Desktop/stress-hydrique-maroc
export DATA_DIR=/mnt/c/Users/joy/Desktop/stress-hydrique-maroc/data
export REPORTS_DIR=/mnt/c/Users/joy/Desktop/stress-hydrique-maroc/reports
```

## C. Exécution détaillée

### Étape 1 — Vérifier les données Silver

Objectif : confirmer que le Sprint 2 fournit les entrées du Sprint 3.

```bash
find "$DATA_DIR/silver" -maxdepth 1 -type f -printf '%f\n'
```

Résultat attendu : `weather_daily.parquet`, `modis_points.parquet` et `rain_stations_daily.parquet`.

### Étape 2 — Exécuter la qualité

Objectif : produire le rapport qualité et arrêter la commande uniquement en cas d'échec critique.

```bash
python -m stress_hydrique quality
```

Résultat observé sur les données du sprint : 65 règles, 62 réussies, 0 échec critique et 3 avertissements.

### Étape 3 — Construire Gold

Objectif : créer un fichier mensuel par zone noyau avec les variables explicatives, les cibles du mois suivant et les périodes train/valid/test/future.

```bash
python -m stress_hydrique build-gold --source open_meteo
```

Résultat observé : cinq fichiers Gold, entre 316 et 317 lignes chacun.

### Étape 4 — Lire les rapports et les sorties

```bash
cat "$REPORTS_DIR/quality_report.md"
find "$DATA_DIR/gold" -maxdepth 1 -type f -printf '%f\n'
```

## D. Démonstration

1. Montrer `data/silver/` et rappeler que Gold dépend de Silver.
2. Exécuter `python -m stress_hydrique quality`.
3. Ouvrir `reports/quality_report.md` et montrer l'absence d'échec critique.
4. Exécuter `python -m stress_hydrique build-gold --source open_meteo`.
5. Montrer les cinq fichiers `*_dataset.parquet` dans `data/gold/`.
6. Expliquer que les trois avertissements sont conservés et documentés, non masqués.

## E. Résultats attendus

Les valeurs réellement observées sont :

- Gold : Chaouia 317, Saïss 317, Haouz 316, Souss-Massa 317, Doukkala 316 lignes.
- Qualité : 0 échec critique et 3 avertissements.

Ces valeurs sont des résultats observés sur l'environnement actuel, pas des exemples théoriques.

## F. Vérifications et tests

```bash
env -u EARTHDATA_USERNAME -u EARTHDATA_PASSWORD python -m pytest tests -q
python -m ruff check src tests
python -m ruff format --check src tests
```

Résultats validés : tests sans échec, 3 tests ignorés pour les deux fixtures agricoles absentes, Ruff réussi et 46 fichiers déjà formatés.

## G. Dépannage

- `No module named scipy` : `python -m pip install "scipy>=1.12"`.
- `No module named pytest` : `python -m pip install "pytest>=8"`.
- `No module named ruff` : `python -m pip install "ruff>=0.4"`.
- `test_requires_credentials` échoue : lancer la suite avec `env -u EARTHDATA_USERNAME -u EARTHDATA_PASSWORD`.
- `quality` renvoie 1 : consulter `reports/quality_report.md` et distinguer les erreurs critiques des avertissements.
- `build-gold` ne trouve pas Silver : vérifier `PROJECT_ROOT`, `DATA_DIR` et la présence des trois fichiers Parquet.

## H. Préparation de l'encadrement

Présenter successivement la couche Silver, le rapport qualité, les avertissements explicitement documentés, puis les cinq fichiers Gold. Expliquer que les cibles portent sur le mois suivant et que les tests anti-fuite vérifient que les données de test ne modifient pas les statistiques d'apprentissage.
