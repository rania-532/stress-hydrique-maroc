# Guide final - Frontend et déploiement

## 1. Contexte et périmètre restant

Les couches Bronze, Silver et Gold, la qualité des données, les modèles, le monitoring et l'API read-only ont déjà été développés dans les sprints précédents.

Ce guide couvre uniquement la finalisation du frontend et le déploiement de l'application.

L'architecture conservée est : frontend React/Vite, API FastAPI, Nginx pour servir le frontend et proxyfier `/api`, Docker Compose pour lancer les services.

## 2. État réel vérifié

Le dépôt se trouve dans : `C:\Users\joy\Desktop\stress-hydrique-maroc`.

Le dépôt contient déjà :

| Élément | Emplacement | Rôle |
|---|---|---|
| API | `src/stress_hydrique/api/` | Routes de consultation |
| Frontend | `frontend/src/main.jsx` | Interface actuelle |
| Client API | `frontend/src/api.js` | Appels HTTP |
| Styles | `frontend/src/style.css` | Mise en page |
| Image API | `Dockerfile.api` | Conteneur FastAPI |
| Image web | `frontend/Dockerfile` | Build Vite et serveur Nginx |
| Proxy web | `frontend/nginx.conf` | Site et proxy `/api` |
| Compose | `docker-compose.yml` | Services `api` et `web` |
| Smoke test | `scripts/smoke_test.sh` | Contrôles HTTP de base |

Routes API présentes : `health`, `zones`, `zones/{zone_id}/timeseries`, `zones/{zone_id}/forecast`, `quality` et `sources`.

L'API renvoie les séries et prévisions sous la forme `{ "zone_id": ..., "rows": [...] }`. Les exemples utilisant directement `data.model`, `data.metrics` ou `data.next_month` doivent donc être adaptés au contrat réel avant implémentation.

## 3. Prérequis et préparation

Logiciels : Git, Python et le venv du projet, Node.js/npm, Docker Desktop et un navigateur.

Depuis PowerShell :

```powershell
cd C:\Users\joy\Desktop\stress-hydrique-maroc
git status --short --branch
git pull --ff-only origin main
```

Ne pas supprimer les fichiers Gold, modèles, rapports ou configurations : ils sont lus par l'API et copiés dans les images Docker.

## 4. Phase frontend

La phase frontend doit être validée avant de reconstruire Docker.

### 4.1 Installer et vérifier

```powershell
cd C:\Users\joy\Desktop\stress-hydrique-maroc\frontend
npm install
npm run
```

Les scripts attendus sont `dev`, `build` et `test`.

### 4.2 Composants à finaliser

Organiser l'interface en composants équivalents aux rôles suivants :

- `ZoneMap` : carte Leaflet et sélection d'une zone ;
- `TimeSeries` : évolution de l'anomalie NDVI, du SPI3 et des variables utiles ;
- `ForecastChart` : observé, prédiction et persistance ;
- `QualityPanel` : résumé du rapport de qualité et avertissements ;
- `SourcesPanel` : nom, URL, licence et statut des sources.

Chaque composant doit gérer le chargement, les erreurs API et l'absence de données. Une absence de prévision doit afficher un message compréhensible.

### 4.3 Intégration des prévisions

Le composant de prévision doit :

1. appeler `/api/zones/{zone_id}/forecast?scenario=A` ;
2. permettre le scénario B si l'interface le propose ;
3. lire le tableau `rows` ;
4. afficher `date`, `target_date`, `y_true`, `y_pred` et `y_persistence` lorsqu'ils existent ;
5. comparer visuellement le modèle à la persistance ;
6. signaler clairement une prévision indisponible ou non promue.

Les métriques ne doivent être affichées que si elles sont réellement fournies par l'API. Aucun score ne doit être inventé côté frontend.

### 4.4 Qualité et sources

Pour la qualité, appeler `GET /api/quality`. Le backend actuel encapsule le rapport dans `{ "report": ... }` : le frontend doit donc lire `response.report`.

Pour les sources, appeler `GET /api/sources`. Le backend actuel renvoie `{ "sources": [...] }`.

Afficher seulement les informations présentes dans `config/sources.yaml`.

### 4.5 Carte, graphiques et affichage

- conserver Leaflet et Plotly ;
- importer explicitement le CSS Leaflet ;
- configurer les icônes Leaflet ;
- donner une hauteur et une largeur au conteneur de carte ;
- vérifier l'affichage sur une largeur réduite ;
- vérifier que la console du navigateur ne contient pas d'erreur bloquante.

### 4.6 Tests frontend

Le dépôt vérifié contient le script npm, mais aucun fichier de test frontend n'a été relevé dans `frontend/src/`. Ajouter des tests ciblés pour le client API, le chargement d'une zone, l'état d'erreur, l'absence de prévision et l'affichage des prédictions.

Exécuter :

```powershell
cd C:\Users\joy\Desktop\stress-hydrique-maroc\frontend
npm test
npm run build
```

Résultat attendu : tests réussis et dossier `frontend/dist/` généré.

### 4.7 Validation manuelle

Terminal 1 :

```powershell
cd C:\Users\joy\Desktop\stress-hydrique-maroc
python -m stress_hydrique serve --host 127.0.0.1 --port 8000
```

Terminal 2 :

```powershell
cd C:\Users\joy\Desktop\stress-hydrique-maroc\frontend
npm run dev
```

Ouvrir `http://localhost:5173` et vérifier la carte, la sélection d'une zone, les séries temporelles, la prévision, la qualité, les sources et les messages d'erreur.

## 5. Phase déploiement local avec Docker

Cette phase commence seulement après validation de `npm test` et `npm run build`.

### 5.1 Construire les images

Depuis la racine, avec Docker Desktop démarré :

```powershell
cd C:\Users\joy\Desktop\stress-hydrique-maroc
docker compose build
```

Les deux images sont construites depuis `Dockerfile.api` et `frontend/Dockerfile`.

### 5.2 Démarrer la pile

```powershell
docker compose up -d
docker compose ps
```

Résultat attendu : le service `api` est healthy, le service `web` est Up, le frontend est publié sur le port `8080` et Nginx transmet `/api` au service interne `api`.

### 5.3 Exécuter le smoke test

Depuis WSL :

```bash
cd /mnt/c/Users/joy/Desktop/stress-hydrique-maroc
bash scripts/smoke_test.sh http://localhost:8080
```

Le script existant vérifie au minimum la santé de l'API et la liste des zones. La validation finale doit aussi contrôler :

1. `GET /` retourne HTTP 200 ;
2. `/api/health` retourne `status=ok` ;
3. `/api/zones` contient une zone connue ;
4. `/api/zones/souss_massa/timeseries` retourne des lignes ;
5. `/api/zones/souss_massa/forecast?scenario=A` retourne des lignes ou un 404 documenté ;
6. `/api/quality` retourne le rapport ;
7. une zone inconnue retourne 404 ;
8. le site s'affiche sans erreur bloquante dans le navigateur.

### 5.4 Démontrer le déploiement local

Ouvrir :

```text
http://localhost:8080
http://localhost:8080/api/docs
```

Présenter dans cet ordre : `docker compose ps`, la page web et la carte, une zone et sa série, la prévision, `/api/docs`, puis le résultat du smoke test.

### 5.5 Arrêter et relancer

```powershell
cd C:\Users\joy\Desktop\stress-hydrique-maroc
docker compose down
docker compose up --build -d
docker compose ps
```

## 6. Publication et accès distant

Cette partie est nécessaire uniquement si la démonstration doit être accessible depuis une autre machine. La démonstration locale Docker reste la validation de référence.

### 6.1 Publication manuelle des images

Prérequis : un compte Docker Hub et un jeton d'accès. Depuis la racine :

```bash
docker login -u <compte-docker-hub>
docker build -f Dockerfile.api -t <compte-docker-hub>/stress-hydrique-api:v0.4.0 .
docker build -f frontend/Dockerfile -t <compte-docker-hub>/stress-hydrique-web:v0.4.0 frontend
docker push <compte-docker-hub>/stress-hydrique-api:v0.4.0
docker push <compte-docker-hub>/stress-hydrique-web:v0.4.0
```

Noter les noms et l'étiquette utilisés dans la documentation de déploiement.

### 6.2 Machine ou VM

Sur la machine cible :

1. installer Docker et Docker Compose ;
2. copier ou cloner le dépôt avec `docker-compose.yml`, les Dockerfiles, `frontend/`, `config/`, `data/`, `models/` et `reports/` ;
3. exécuter `docker compose up -d` ;
4. lancer `bash scripts/smoke_test.sh http://localhost:8080` ;
5. tester l'URL depuis un autre poste.

Le dépôt vérifié contient `docker-compose.yml`, mais pas `docker-compose.prod.yml`. Il ne faut donc pas donner une commande utilisant ce fichier sans le créer et le valider séparément.

### 6.3 URL temporaire pour une démonstration

Si aucun serveur n'est disponible, conserver Docker sur l'ordinateur de démonstration et utiliser un tunnel déjà choisi par l'équipe, pointant vers le port `8080`. Tester ensuite :

```bash
bash scripts/smoke_test.sh https://<adresse-publique>
```

L'ordinateur doit rester allumé et connecté pendant la présentation.

## 7. Dépannage ciblé

| Symptôme | Vérification et correction |
|---|---|
| `npm` introuvable | Installer Node.js, rouvrir le terminal et vérifier `node --version` puis `npm --version`. |
| Le site s'affiche sans données | Vérifier que `api` est lancé et que `/api/health` répond. |
| La carte déborde | Vérifier le CSS Leaflet et une hauteur explicite sur le conteneur de carte. |
| Les marqueurs n'apparaissent pas | Vérifier les coordonnées renvoyées par `/api/zones` et les icônes Leaflet. |
| Les graphiques sont vides | Inspecter le JSON de `rows` et les erreurs de la console du navigateur. |
| `docker compose up` ne trouve pas de configuration | Se placer dans `C:\Users\joy\Desktop\stress-hydrique-maroc`. |
| `api` est unhealthy | Exécuter `docker compose logs api` et tester `/api/health`. |
| Nginx ne trouve pas `api` | Vérifier le nom du service Compose et démarrer les deux services ensemble. |
| Le smoke test échoue | Exécuter chaque URL manuellement et corriger le premier contrôle en échec. |
| L'URL distante ne répond pas | Vérifier le conteneur web, le port 8080 et la cible du tunnel. |

## 8. Livrables attendus

### Phase frontend

- composants de carte, séries, prévisions, qualité et sources ;
- client API aligné avec les réponses réelles de FastAPI ;
- gestion du chargement, des erreurs et de l'absence de données ;
- tests frontend ;
- build Vite réussi dans `frontend/dist/` ;
- interface vérifiée dans un navigateur.

### Phase déploiement

- images API et web construites ;
- `docker-compose.yml` validé ;
- services `api` et `web` démarrés ;
- frontend accessible sur `http://localhost:8080` ;
- API accessible via le proxy web et documentée sur `/api/docs` ;
- smoke test exécuté ;
- procédure d'accès distant choisie et documentée si nécessaire.

## 9. Critères de fin

Le périmètre frontend et déploiement est terminé lorsque :

- `npm test` passe ;
- `npm run build` passe ;
- la carte, les séries, les prévisions, la qualité et les sources sont visibles ou signalées comme indisponibles ;
- les données affichées correspondent aux réponses de l'API ;
- `docker compose build` passe ;
- `docker compose up -d` démarre les deux services ;
- `/api/health` et `/api/zones` répondent derrière le frontend ;
- la prévision et le rapport qualité sont testés sur une zone connue ;
- une zone inconnue renvoie 404 ;
- le smoke test final est vert ;
- la démonstration dans un navigateur est reproductible depuis ce guide.
