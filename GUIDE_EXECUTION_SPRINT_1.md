# Guide d'exécution du Sprint 1

## A. Présentation

Le Sprint 1 établit le socle du projet Stress hydrique et végétation au Maroc : configuration des
zones et sources, parseurs météo, pluie, MODIS et agriculture, clients d'ingestion, CI et décisions
d'architecture.

Les tests réseau restent simulés. Les tests AppEEARS, data.gov.ma et Databricks qui nécessitent un
compte ou un accès externe sont manuels et ne sont pas déclarés comme validés ici.

## B. Prérequis

- Windows PowerShell.
- Python 3.12 recommandé par le guide ; l'environnement présent utilise Python 3.14.6.
- Dépendances déjà installées dans `.venv`.
- Aucun secret à afficher. Les identifiants Earthdata doivent être fournis uniquement par variables
  d'environnement temporaires.

Répertoire du dépôt :

```powershell
Set-Location C:\Users\joy\Desktop\stress-hydrique-maroc
```

Activation facultative du venv :

```powershell
.venv\Scripts\Activate.ps1
```

## C. Exécution détaillée

### Étape 1 — Vérifier la configuration

Terminal PowerShell, depuis la racine du dépôt :

```powershell
.venv\Scripts\python.exe -c "from stress_hydrique import config; print(sorted(config.load_zones())); print([s['id'] for s in config.load_sources()])"
```

Résultat attendu : les zones et les identifiants de sources sont affichés sans erreur YAML.

### Étape 2 — Exécuter les tests locaux

Pour éviter le répertoire temporaire Windows non accessible observé sur cette machine :

```powershell
$env:TEMP='C:\Users\joy\Desktop\Stress_Hydrique\pytest-tmp'
$env:TMP=$env:TEMP
.venv\Scripts\python.exe -m pytest tests
```

Résultat observé lors de la validation : 31 tests réussis et 3 tests ignorés faute de fixtures
agricoles. Les tests ignorés concernent S1-10.

### Étape 3 — Vérifier les clients sans réseau

```powershell
.venv\Scripts\python.exe -m pytest tests/test_ingestion_appeears.py tests/test_ingestion_datagouv.py tests/test_ingestion_weather.py
```

Résultat attendu : les clients utilisent `FakeSession` et ne lancent aucun appel réseau.

### Étape 4 — Test manuel AppEEARS, si les identifiants sont disponibles

Dans PowerShell, depuis la racine du dépôt :

```powershell
$env:EARTHDATA_USERNAME='IDENTIFIANT_TEMPORAIRE'
$env:EARTHDATA_PASSWORD='MOT_DE_PASSE_TEMPORAIRE'
.venv\Scripts\python.exe -c "from stress_hydrique.ingestion import appeears as a; c=a.AppEEARSClient(); c.login(); t=a.build_point_task('test_api',[{'id':'souss3','category':'souss_massa','latitude':30.33367,'longitude':-9.579686}],'2024-01-01','2024-03-31'); print(c.submit(t))"
```

Résultat attendu : un identifiant de tâche AppEEARS. Le statut doit ensuite être vérifié dans le
portail AppEEARS. Ne jamais commiter ces variables.

### Étape 5 — Test manuel CKAN data.gov.ma

```powershell
.venv\Scripts\python.exe -c "from stress_hydrique.ingestion import datagouv; print(datagouv.list_resources('production-vegetale-2010-2022'))"
```

Si le portail utilise une autre adresse CKAN, noter l'adresse réelle dans `config/sources.yaml` après
vérification manuelle du lien « API de consommation ».

### Étape 6 — CI

Le workflow est défini dans `.github/workflows/ci.yml`. Après poussée sur GitHub, ouvrir une pull
request vers `main` et vérifier les jobs `python` et `secrets`.

## D. Démonstration

Présenter successivement `config/zones.yaml`, `config/sources.yaml`, les parseurs sous `src/`, puis
les tests ciblés. Montrer ensuite `.github/workflows/ci.yml` et les ADR sous `docs/adr/`.

## E. Résultats attendus

Les nombres de tests ci-dessus sont des résultats réellement observés dans l'environnement courant.
Les appels AppEEARS, CKAN et Databricks ne sont pas présentés comme réussis tant qu'ils n'ont pas été
exécutés avec leurs accès réels.

## F. Checklist

- [x] Configuration YAML chargée.
- [x] Parseurs météo, pluie et MODIS testés.
- [x] Clients météo testés sans réseau.
- [x] Client AppEEARS testé avec session factice.
- [x] Client CKAN testé avec session factice.
- [x] CI ajoutée.
- [ ] Test réseau AppEEARS réalisé et noté.
- [ ] Adresse CKAN D9 confirmée et notée.
- [ ] Fixtures agricoles ajoutées et tests S1-10 exécutés.
- [ ] Tests Databricks réalisés et ADR-0003 complétée.
- [ ] Signatures des trois membres ajoutées à l'ADR-0002.

## G. Dépannage

- Erreur de permission dans `pytest` : définir `TEMP` et `TMP` comme à l'étape 2.
- Erreur Earthdata : vérifier les variables temporaires et le compte NASA Earthdata.
- Erreur CKAN : vérifier l'adresse « API de consommation » du jeu de données.
- Tests agricoles ignorés : placer les deux fichiers XLSX demandés dans `tests/fixtures/` avec les
  noms exacts du guide.
- Ruff signale des fichiers hérités non formatés : traiter ces fichiers séparément, sans mélanger ce
  nettoyage avec les tickets du Sprint 1.

## H. Séance d'encadrement

1. Afficher l'arborescence et les deux fichiers de configuration.
2. Lancer les tests ciblés puis la suite complète.
3. Montrer le code des clients et les tests avec sessions factices.
4. Montrer le workflow GitHub Actions.
5. Présenter les ADR et expliquer les validations encore manuelles.
