# Dépannage

Lire en priorité la dernière ligne de l'erreur et le fichier cité. Les commandes
ci-dessous sont exécutées depuis la racine du dépôt, avec le venv activé.

| Symptôme | Cause probable | Solution |
|---|---|---|
| `ModuleNotFoundError: stress_hydrique` | Venv non activé ou projet non installé | Activer `.venv`, puis `pip install -e .` |
| `pytest` ne trouve pas une fixture | Fichier absent ou mal nommé | Vérifier `tests/fixtures/` et le nom attendu par le ticket |
| Un hook pre-commit modifie des fichiers | Ruff ou un formateur a corrigé le style | `git add` à nouveau puis relancer le commit |
| Commit refusé pour son message | Message non conventionnel | Utiliser `type(scope): description`, par exemple `test(metrics): couvre les cas limites` |
| `ruff check` signale un import | Imports mal ordonnés | Lancer `ruff check --fix src tests` puis relire le diff |
| `git push` est refusé sur `main` | Branche protégée | Créer une branche, pousser et ouvrir une pull request |
| Conflit pendant la mise à jour | Deux branches ont modifié les mêmes lignes | `git fetch && git rebase origin/main`, résoudre, `git add`, `git rebase --continue` |
| `mlruns/` ou `mlflow.db` apparaît | Artefacts MLflow locaux | Ils sont ignorés par Git ; ne pas les ajouter |
| `train : trop peu de lignes` | Zone sans météo ou période trop courte | Ingérer la zone et vérifier les périodes dans `config/zones.yaml` |
| `build-gold` ne crée pas une zone | MODIS ou météo absente | Ingérer les deux sources pour la zone concernée |
| `quality` renvoie le code 1 | Échec critique de qualité | Lire `reports/quality_report.md`, corriger la collecte ou isoler les lignes en quarantaine |
| `AppEEARSError: EARTHDATA_USERNAME...` | Variables absentes | Définir les variables dans `.env` local ou les secrets CI |
| AppEEARS reste en attente | Tâche asynchrone non terminée | Attendre le statut `done`, puis relancer le téléchargement |
| `npm ci` échoue | `package-lock.json` absent ou désynchronisé | Exécuter `npm install` dans `frontend/`, puis commiter le lockfile |
| Site ouvert mais données absentes | API non démarrée | Lancer `docker compose up -d` ou `uvicorn stress_hydrique.api.main:app` |
| Graphiques absents | Erreur JavaScript ou CSP trop stricte | Ouvrir la console navigateur et vérifier les sources Leaflet/Plotly autorisées |
| nginx ne trouve pas `api` | API arrêtée ou réseau différent | `docker compose up` et vérifier le nom de service `api` |
| Réponse `429` | Limitation de débit nginx | Comportement attendu au-delà de 10 requêtes/s ; ralentir le client |
| `smoke_test.sh` échoue | Un contrôle nommé reçoit une réponse inattendue | Exécuter manuellement le `curl` correspondant et lire la réponse |

## Vérifications rapides

```bash
git status
which python                 # Windows PowerShell : where.exe python
python -m pytest tests/test_metrics.py -q
ruff check src tests
docker compose ps
docker compose logs --tail=50 api web
```
