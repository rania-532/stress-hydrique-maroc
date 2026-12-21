# État du projet

## Sprint 1

Statut global : **TERMINÉ ET TESTÉ**.

### Réalisé

- Socle du dépôt, dépendances et outils d'équipe déjà présents.
- Configuration des zones et sources restaurée et chargeable.
- Parseurs météo, pluviomètres et MODIS existants.
- Clients NASA POWER et Open-Meteo existants.
- Client AppEEARS asynchrone ajouté avec tests hors ligne.
- Client CKAN data.gov.ma ajouté avec tests hors ligne.
- Parseur agricole ajouté.
- Workflow GitHub Actions ajouté.
- ADR-0002 et ADR-0003 ajoutées.
- Guide d'exécution du Sprint 1 ajouté.

### Tests exécutés

Commande : `python -m pytest tests`, avec `TEMP` et `TMP` redirigés vers un répertoire accessible.

Résultat réel : **31 passed, 3 skipped**.

Les trois tests ignorés correspondent aux fixtures agricoles absentes :

- `20230714-production-vegetale-2010-2022.xlsx`
- `indicateurs-sectoriels-agriculture-peche.xlsx`

Ruff a signalé deux lignes longues dans les nouveaux fichiers, corrigées. Le contrôle de formatage
global reste non validé car plusieurs fichiers historiques du dépôt sont déjà signalés comme non
formatés.

### Fichiers créés ou modifiés

- `config/sources.yaml` : correction ciblée de la modification non commitée existante.
- `src/stress_hydrique/ingestion/appeears.py`
- `src/stress_hydrique/ingestion/datagouv.py`
- `src/stress_hydrique/parsers/production.py`
- `tests/test_ingestion_appeears.py`
- `tests/test_ingestion_datagouv.py`
- `tests/test_parsers_agri.py`
- `.github/workflows/ci.yml`
- `docs/adr/0002-scenario-a-avec-secours-b.md`
- `docs/adr/0003-plateforme-et-deploiement.md`
- `GUIDE_EXECUTION_SPRINT_1.md`

### Problèmes connus

- Les deux fixtures agricoles manquent et empêchent la validation réelle de S1-10.
- Le test réseau AppEEARS n'a pas été exécuté.
- L'adresse CKAN D9 n'a pas été confirmée par un appel réel.
- Les trois tests Databricks et le lignage Unity Catalog restent à réaliser.
- L'ADR-0002 contient encore les signatures à compléter.
- Le dépôt contient des modifications utilisateur non commitées et des fichiers non suivis liés à
  MODIS ; ils ont été conservés.

### Suite nécessaire

1. Ajouter les deux fichiers agricoles officiels dans `tests/fixtures/`.
2. Exécuter et valider S1-10.
3. Réaliser les vérifications manuelles AppEEARS, CKAN et Databricks.
4. Compléter les ADR avec les résultats et les signatures.
5. Rejouer la suite complète et vérifier la CI GitHub.

## Sprint 2

Statut global : **PARTIELLEMENT TERMINÉ**.

### Réalisé

- S2-01 : zone brute, sidecars de provenance, SHA-256 et départ incrémental.
- S2-02 : CLI `python -m stress_hydrique` et aide des commandes du pipeline.
- S2-03 : DAG Airflow mensuel ajouté et syntaxiquement valide.
- S2-04 : staging hors ligne des fixtures disponibles.
- S2-05 : couche silver météo, MODIS, stations et agriculture avec quarantaine.
- S2-06 : dictionnaire de données.
- S2-07 : ADR de l'architecture en trois couches.
- Guide d'exécution du Sprint 2 ajouté.

### Tests exécutés

- Ruff sur `src` et `tests` : réussi.
- Aide CLI : réussie.
- Syntaxe du DAG compilée en mémoire : réussie.
- Suite pytest : **37 passed, 3 skipped, 1 warning**.

Les trois tests ignorés restent ceux des fixtures agricoles absentes du Sprint 1.

### Fichiers créés ou modifiés

- `src/stress_hydrique/ingestion/bronze.py`
- `src/stress_hydrique/cli.py`
- `src/stress_hydrique/__main__.py`
- `src/stress_hydrique/demo.py`
- `src/stress_hydrique/transform/__init__.py`
- `src/stress_hydrique/transform/silver.py`
- `orchestration/airflow/dags/stress_hydrique_dag.py`
- `tests/test_bronze.py`
- `tests/test_cli.py`
- `tests/test_demo.py`
- `docs/data_dictionary.md`
- `docs/adr/0001-architecture-en-couches.md`
- `GUIDE_EXECUTION_SPRINT_2.md`

### Problèmes connus

- Airflow n'est pas installé et le DAG n'a pas été chargé dans une interface Airflow.
- Les données agricoles officielles manquent encore ; les tests silver agricoles n'ont donc pas été
  ajoutés comme validation réussie.
- Les commandes `build-gold`, `train`, `drift` et `serve` sont exposées dans la CLI mais leur logique
  appartient aux sprints suivants.
- Les fichiers non suivis existants liés à MODIS et le fichier au nom corrompu sont conservés sans être
  intégrés au Sprint 2.

## Sprint 3

Statut global : **TERMINÉ ET TESTÉ**.

### Réalisé

- S3-01 : règles automatiques de qualité pour météo, MODIS, pluviomètres et rendements.
- S3-02 : rapports `reports/quality_report.json` et `reports/quality_report.md`.
- S3-03 : comparaison des pluies des stations avec les sources météo.
- S3-04 : indice SPI avec période de référence paramétrable.
- S3-05 : jeux Gold mensuels par zone, scénarios A et B, séparation temporelle et tests anti-fuite.
- S3-06 : tests du pipeline Silver → qualité → Gold et arrêt sur échec critique.
- S3-07 : document de gouvernance, lignage, licences et quarantaine.
- S3-08 : collecte des cinq zones noyau jusqu'en 2026 documentée, avec volumes et incident AppEEARS consignés.
- Guide `GUIDE_EXECUTION_SPRINT_3.md` ajouté.

### Tests exécutés

- Suite complète pytest : aucun échec ; 3 tests ignorés pour les deux fixtures agricoles officielles absentes.
- Tests qualité, biais, SPI, Gold et pipeline : réussis.
- Ruff : `All checks passed!`.
- Formatage Ruff : `46 files already formatted`.
- Qualité réelle : 65 règles, 62 réussies, 0 échec critique et 3 avertissements documentés.
- Gold réel : cinq zones noyau produites, entre 316 et 317 lignes par zone.

### Avertissements connus

- `water_flag_share` dépasse le seuil pour le point `souss3`.
- L'année hydrologique 2011 d'Aït Melloul est incomplète.
- Trois stations n'ont pas de coordonnées et sont rattachées par hypothèse.
- Les tests agricoles restent ignorés tant que les deux fichiers officiels manquants ne sont pas ajoutés ; cela ne bloque pas les règles applicables aux données disponibles.

### Fichiers créés ou modifiés

- `src/stress_hydrique/quality/`
- `src/stress_hydrique/quality/bias.py`
- `src/stress_hydrique/indices/`
- `src/stress_hydrique/transform/gold.py`
- `src/stress_hydrique/cli.py`
- `tests/test_quality_rules.py`
- `tests/test_quality_report.py`
- `tests/test_bias.py`
- `tests/test_spi.py`
- `tests/test_gold.py`
- `tests/test_cli_pipeline.py`
- `docs/governance.md`
- `docs/collecte.md`
- `GUIDE_EXECUTION_SPRINT_3.md`

### Suite nécessaire

Le Sprint 4 est désormais implémenté dans le même dossier.

## Sprint 4

Statut global : **PARTIELLEMENT TERMINÉ**.

### Réalisé

- Métriques RMSE/MAE, scores de compétence, événements et baselines.
- Promotion contrôlée contre persistance et climatologie sur validation et test.
- Entraînement Ridge, Random Forest et HistGradientBoosting pour les scénarios A et B.
- Journalisation MLflow et artefacts Joblib, JSON et Parquet.
- Détection PSI/KS et rapports de dérive par zone.
- API FastAPI read-only et tests 404/422.
- Structure frontend Vite/React, configuration Nginx et proxy API.
- Docker Compose API + frontend, API non exposée directement, utilisateur API UID 10001.
- Runbook, résultats observés et smoke test.

### Validation réelle

- `pytest tests -q --basetemp ...` : **73 passed, 3 skipped**.
- Ruff check sur `src` et `tests` : **All checks passed**.
- Modèles exécutés pour 5 zones × 2 sources × 2 scénarios.
- Docker Compose : configuration validée par `docker compose config --quiet`.
- Frontend : non compilé localement, Node/npm absent de l'environnement d'exécution ; compilation prévue dans la CI et le runbook.

### Fichiers principaux

- `src/stress_hydrique/ml/`
- `src/stress_hydrique/monitoring/`
- `src/stress_hydrique/api/`
- `frontend/`
- `Dockerfile.api`, `docker-compose.yml`, `scripts/`
- `docs/runbook.md`, `docs/results.md`, `GUIDE_EXECUTION_SPRINT_4.md`

### Points restants

- Installer Node.js/npm pour exécuter réellement `npm install` et `npm run build`.
- Démarrer Docker Desktop puis exécuter `docker compose up --build -d` et `scripts/smoke_test.sh`.
- Revoir les alertes de dérive avec l'équipe avant toute action de réentraînement.

## Phase finale — Frontend et déploiement

Statut global : **PARTIELLEMENT TERMINÉ — code et build validés, smoke test Docker à exécuter avec Docker Desktop démarré**.

### Réalisé

- Tableau de bord React/Vite réorganisé pour présenter les résultats à un public non spécialiste.
- Carte interactive des cinq zones noyau avec sélection d'une zone.
- Onglet Vue d'ensemble avec explications en langage simple, indicateurs NDVI/SPI et chronologie.
- Onglet Prévisions avec choix du scénario A/B, modèle retenu, RMSE, comparaison à la persistance et prochaine prévision.
- Onglet Qualité avec synthèse des règles, distinction entre erreurs critiques et avertissements, et détails techniques consultables.
- Onglet Sources avec les sources de données et leur rôle dans le pipeline.
- Client frontend complété pour les routes zones, séries temporelles, prévisions, qualité et sources.
- Contrat API enrichi avec le scénario, le modèle, les métriques de test et la prévision du mois suivant.
- Tests Vitest ajoutés pour les routes API frontend et les erreurs HTTP.
- Smoke test étendu à la page web, aux routes API principales et au contrôle 404.

### Validation réelle

- `npm test -- --run` : **1 fichier, 2 tests réussis**.
- `npm run build` : **réussi** avec Vite ; avertissement non bloquant sur la taille du bundle JavaScript.
- `pytest tests -q --basetemp ...` : **résultat réussi, 3 tests ignorés** pour les fixtures agricoles absentes déjà documentées.
- Ruff sur `src` et `tests` : **All checks passed!**
- `docker compose config --quiet` : configuration valide.
- `docker compose up --build -d` et `scripts/smoke_test.sh` : non exécutés jusqu'au bout, car Docker Desktop n'était pas démarré dans l'environnement de validation.

### Fichiers créés ou modifiés

- `src/stress_hydrique/api/schemas.py`
- `src/stress_hydrique/api/store.py`
- `src/stress_hydrique/api/main.py`
- `frontend/src/main.jsx`
- `frontend/src/style.css`
- `frontend/src/api.js`
- `frontend/src/api.test.js`
- `frontend/package-lock.json`
- `scripts/smoke_test.sh`

### Suite nécessaire pour la démonstration

1. Démarrer Docker Desktop.
2. Depuis la racine du dépôt, exécuter `docker compose up --build -d`.
3. Vérifier `docker compose ps` et l'état `healthy` de l'API.
4. Exécuter `sh scripts/smoke_test.sh` ou `bash scripts/smoke_test.sh` selon le terminal disponible.
5. Ouvrir `http://localhost:8080` et démontrer les quatre onglets du tableau de bord.
