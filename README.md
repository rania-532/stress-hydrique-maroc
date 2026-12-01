# Stress hydrique et végétation au Maroc
 
Plateforme de données et d'IA : collecte automatique de données ouvertes (météo, pluviomètres,
végétation MODIS, rendements), contrôle de qualité, jeu de données par zone, modèle de prédiction de
l'état de la végétation au mois suivant, API (FastAPI), site (React) et déploiement (nginx + Docker).
 
Documentation de référence : `GUIDE_TECHNIQUE` (fourni avec le projet), `docs/` et `CONTRIBUTING.md`.
 
## Démarrage rapide (5 minutes)
 
Prérequis : Python 3.12 (3.11 accepté), Git, Node 22 (seulement pour le site), Docker (optionnel).
 
```bash
git clone <url-du-depot> stress-hydrique-maroc
cd stress-hydrique-maroc
 
python3.12 -m venv .venv
source .venv/bin/activate              # Windows PowerShell : .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e .
 
pre-commit install
pre-commit install --hook-type commit-msg
 
pytest                                  # 88 tests, ~1 minute
python -m stress_hydrique demo          # pipeline complet hors ligne sur les fichiers de tests
uvicorn stress_hydrique.api.main:app    # API : http://localhost:8000/api/docs
```
 
Site en développement : `cd frontend && npm install && npm run dev` (http://localhost:5173).
Tout avec Docker : `docker compose up --build` (http://localhost).
 
## Organisation
 
```
config/        zones.yaml (zones et points), sources.yaml (registre des sources)
src/stress_hydrique/
  ingestion/   clients NASA POWER, Open-Meteo, AppEEARS, data.gov.ma, zone brute
  parsers/     lecture des fichiers (Excel de pluie, production, MODIS, météo)
  transform/   silver (propre) et gold (jeu de données mensuel)
  quality/     règles de qualité, rapport, biais des sources de pluie
  indices/     SPI
  ml/          entraînement, mesures, comparaison aux références
  monitoring/  dérive des données
  api/         FastAPI
frontend/      React + Vite + Leaflet + Plotly
docker/        Dockerfiles et nginx.conf
orchestration/ DAG Airflow
deploy/        artefacts embarqués dans l'image de l'API
tests/         tests automatiques et fichiers réels de test
docs/          décisions d'architecture, dictionnaire de données, fiche du modèle, aide-mémoire
```
 
## Règles d'équipe en trois lignes
 
1. Jamais de commit direct sur `main` : une branche par ticket, une pull request relue par un autre rôle.
2. Messages de commit au format `type(portée): description` (voir `CONTRIBUTING.md`).
3. Aucun secret ni fichier de données lourd dans Git (`.env`, `data/`, `models/` sont ignorés).
