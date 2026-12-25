# Sécurité : liste de contrôle et commandes

Cette liste correspond au ticket S6-01. Les cases sont cochées uniquement quand
le contrôle a été exécuté dans le dépôt ou dans l'environnement de déploiement.

## 1. Secrets

- [x] `.env` est ignoré par Git et seul `.env.example` sans valeur est versionné.
- [ ] Les secrets CI `DOCKERHUB_USERNAME` et `DOCKERHUB_TOKEN` sont configurés dans GitHub (à vérifier dans les paramètres du dépôt).
- [ ] Le jeton Docker Hub est un access token à droits limités (à vérifier dans Docker Hub).
- [x] Les identifiants Earthdata sont lus depuis les variables d'environnement ; aucun fichier JSON de requête ne les contient.
- [ ] L'authentification à deux facteurs GitHub et Docker Hub est activée (vérification nécessitant les comptes concernés).

Commandes à exécuter :

```bash
pre-commit run gitleaks --all-files
gitleaks detect --source . --log-opts="--all"
```

Si un secret a été commité : le révoquer immédiatement puis en créer un autre.
Effacer le commit ne suffit pas.

## 2. Dépendances

- [ ] `pip-audit -r requirements.txt` est sans vulnérabilité corrigeable.
- [ ] `cd frontend && npm audit --omit=dev` est sans vulnérabilité corrigeable.
- [x] Les dépendances frontend sont verrouillées par `package-lock.json`.
- [ ] Les versions Python sont figées par hash (reporté : les fichiers requirements utilisent actuellement des bornes de version).

```bash
pip-audit -r requirements.txt
cd frontend && npm audit --omit=dev
```

## 3. Images Docker

- [ ] `trivy image --severity CRITICAL,HIGH --ignore-unfixed <compte>/stress-hydrique-api:v1.0.0` est sans vulnérabilité critique/haute corrigeable.
- [x] L'image API utilise l'UID non-root `10001`.
- [x] Les services sont configurés avec `read_only: true` et `no-new-privileges`.

```bash
docker compose run --rm api id
docker compose exec api sh -c 'touch /app/x'
```

La première commande doit afficher un UID `10001` et la seconde doit échouer.

## 4. nginx et API

- [x] Seul `web` expose un port ; `api` reste interne au réseau Compose.
- [x] nginx limite `/api/` à 10 requêtes/s par adresse avec une rafale de 20.
- [x] `X-Content-Type-Options`, `X-Frame-Options` et `Referrer-Policy` sont ajoutés.
- [x] Une Content-Security-Policy compatible avec React, Plotly, Leaflet et les tuiles OpenStreetMap est configurée.
- [x] L'API n'expose que des routes `GET`.
- [x] Les paramètres sont validés par Pydantic ; un scénario autre que `A` ou `B` renvoie 422.

Le script `scripts/smoke_test.sh` vérifie les routes principales et la réponse
404 sur l'instance finale. L'ajout des contrôles d'en-têtes et de route SPA
reste reporté avec le ticket smoke test.

## 5. Données et gouvernance

- [x] Aucun champ personnel n'est requis par le pipeline.
- [x] Le registre des sources est maintenu dans `config/sources.yaml`.
- [ ] Les licences et attributions de chaque source sont confirmées avant publication (revue humaine requise).

## Contrôles reportés

Les contrôles dépendant d'un compte GitHub/Docker Hub, d'une image poussée ou
d'outils non installés localement restent explicitement non cochés. Ils doivent
être exécutés avant l'étiquette de publication `v1.0.0`.
