# Runbook Sprint 4

## Préparation

Depuis la racine du projet, activer l'environnement Python puis définir `PROJECT_ROOT`, `DATA_DIR`, `MODELS_DIR` et `REPORTS_DIR` si les chemins par défaut ne conviennent pas. Les artefacts Gold doivent exister avant l'entraînement.

## Modèles et monitoring

```powershell
python -m stress_hydrique build-gold --source open_meteo
python -m stress_hydrique train --scenario A
python -m stress_hydrique train --scenario B
python -m stress_hydrique drift
```

Les modèles Joblib, métriques JSON et prévisions Parquet sont écrits dans `models/`. Les rapports de dérive sont écrits dans `reports/drift_<zone>.json`.

## API locale

```powershell
python -m stress_hydrique serve --host 127.0.0.1 --port 8000
```

Puis ouvrir <http://127.0.0.1:8000/api/docs>. Les routes sont en lecture seule.

## Démonstration hors ligne

Sous WSL :

```bash
bash scripts/demo_offline.sh
```

Cette commande utilise uniquement les fixtures locales et régénère les couches Silver, les rapports, Gold, les modèles A/B et les rapports de dérive.

## Docker

Avec Docker Desktop démarré :

```powershell
docker compose up --build -d
bash scripts/smoke_test.sh http://localhost:8080
```

Pour arrêter : `docker compose down`. Le navigateur utilise `http://localhost:8080`; l'API reste interne au réseau Compose.
