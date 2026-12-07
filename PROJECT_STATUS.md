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
