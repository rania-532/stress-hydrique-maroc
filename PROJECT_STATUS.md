# État du projet

## Sprint 1

Statut global : **PARTIELLEMENT TERMINÉ**.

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
