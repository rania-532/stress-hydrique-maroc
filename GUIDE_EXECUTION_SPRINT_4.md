# Guide d'exécution — Sprint 4

## A. Présentation

Le Sprint 4 ajoute les modèles de prévision, la comparaison à des baselines, la promotion contrôlée, la détection de dérive, une API FastAPI read-only, un frontend Vite/React et un déploiement Docker Compose. Les scénarios sont : A (anomalie NDVI du mois suivant) et B (SPI3 du mois suivant).

## B. Prérequis

- Windows + WSL Ubuntu ou PowerShell avec Python 3.12/3.13 et l'environnement `.venv`.
- Les couches Silver et Gold du Sprint 3.
- Pour l'API locale : `fastapi`, `uvicorn`, `pandas`, `pyarrow`, `scikit-learn`, `joblib`, `mlflow`.
- Pour le frontend : Node.js/npm.
- Pour Docker : Docker Desktop démarré uniquement pour la partie Docker.

Depuis la racine du projet, les variables peuvent être définies ainsi sous PowerShell :

```powershell
$env:PROJECT_ROOT = (Get-Location).Path
$env:DATA_DIR = Join-Path $env:PROJECT_ROOT 'data'
$env:MODELS_DIR = Join-Path $env:PROJECT_ROOT 'models'
$env:REPORTS_DIR = Join-Path $env:PROJECT_ROOT 'reports'
```

## C. Modèles et dérive

Terminal : PowerShell ou terminal WSL, répertoire : racine du projet.

```powershell
python -m stress_hydrique build-gold --source open_meteo
python -m stress_hydrique build-gold --source nasa_power
python -m stress_hydrique train --source open_meteo --scenario A
python -m stress_hydrique train --source open_meteo --scenario B
python -m stress_hydrique train --source nasa_power --scenario A
python -m stress_hydrique train --source nasa_power --scenario B
python -m stress_hydrique drift
```

Résultat attendu : cinq jeux Gold par source, des métriques JSON, modèles Joblib et prévisions Parquet. Les modèles Open-Meteo sont dans `models/`; ceux de NASA POWER dans `models/nasa_power/`. Les rapports de dérive sont dans `reports/drift_<zone>.json`.

## D. Démonstration hors ligne

Terminal WSL, racine du projet :

```bash
bash scripts/demo_offline.sh
```

Cette commande met en place les fixtures, reconstruit Silver, exécute la qualité, construit Gold, entraîne A et B puis produit la dérive. Elle ne contacte aucune API externe.

## E. API locale

Terminal 1, racine du projet :

```powershell
python -m stress_hydrique serve --host 127.0.0.1 --port 8000
```

Terminal 2 :

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
Invoke-RestMethod http://127.0.0.1:8000/api/zones
Invoke-RestMethod http://127.0.0.1:8000/api/zones/souss_massa/timeseries
Invoke-RestMethod 'http://127.0.0.1:8000/api/zones/souss_massa/forecast?scenario=A'
```

La documentation interactive est disponible à `http://127.0.0.1:8000/api/docs`. Une zone inconnue renvoie 404 et un scénario autre que A/B renvoie 422.

## F. Frontend

Dans `frontend/`, installer les dépendances puis compiler :

```powershell
npm install
npm run build
```

Pour le développement, démarrer l'API puis exécuter `npm run dev`. Le frontend est alors accessible sur `http://localhost:5173`.

## G. Docker et smoke test

Docker Desktop doit être démarré pour cette seule partie. Depuis la racine :

```powershell
docker compose up --build -d
```

Dans WSL ou avec curl disponible :

```bash
bash scripts/smoke_test.sh http://localhost:8080
```

Sortie attendue : `smoke_test: OK`. Arrêt : `docker compose down`.

## H. Checklist

- [ ] Les Gold des deux sources existent dans `data/gold/<source>/`.
- [ ] Les métriques A et B existent pour les cinq zones.
- [ ] Chaque promotion est justifiée dans le JSON ; un modèle non conforme est refusé.
- [ ] Les rapports PSI/KS existent dans `reports/`.
- [ ] `/api/health`, `/api/zones`, `/api/quality` répondent.
- [ ] `npm run build` est vert.
- [ ] `scripts/smoke_test.sh` affiche `smoke_test: OK`.
- [ ] Les tests Python et Ruff passent.

## I. Dépannage

- `FileNotFoundError` sur Gold : exécuter `build-gold` pour la source concernée.
- `mlflow` inaccessible : vérifier les droits d'écriture sur `models/` et le répertoire courant.
- API 404 sur une prévision : entraîner le scénario demandé.
- `npm` introuvable : installer Node.js puis rouvrir le terminal.
- Docker indisponible : démarrer Docker Desktop, puis relancer `docker compose up --build -d`.
