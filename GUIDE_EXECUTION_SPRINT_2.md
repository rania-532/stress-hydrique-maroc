# Guide d'exécution du Sprint 2

## A. Présentation

Le Sprint 2 ajoute la zone brute avec provenance, une CLI commune, la démonstration hors ligne, la
couche silver en Parquet, l'orchestration Airflow et la documentation des données et de l'architecture.

## B. Prérequis

- Dépôt sur `main` avec le Sprint 1 fusionné.
- Environnement virtuel `.venv` activé ou appel direct à `.venv\Scripts\python.exe`.
- Installation éditable du projet : `python -m pip install -e .`.
- Python 3.12 recommandé par le guide ; l'environnement contrôlé utilise Python 3.14.6.
- Airflow doit être installé dans un environnement séparé pour sa validation réelle.

Répertoire de départ pour toutes les commandes :

```powershell
Set-Location C:\Users\joy\Desktop\stress-hydrique-maroc
```

## C. Étapes d'exécution

### 1. Vérifier la CLI

Objectif : vérifier que le point d'entrée du pipeline est disponible.

```powershell
.venv\Scripts\python.exe -m stress_hydrique --help
```

Résultat attendu : les commandes `ingest-weather`, `ingest-modis`, `stage-demo`, `build-silver`,
`quality`, `build-gold`, `train`, `drift`, `demo` et `serve` apparaissent.

### 2. Préparer la démonstration hors ligne

Objectif : copier uniquement les fixtures existantes vers `data/raw`.

```powershell
.venv\Scripts\python.exe -m stress_hydrique stage-demo
Get-ChildItem data\raw -Recurse -File
```

Les deux fichiers agricoles absents du dépôt sont ignorés et ne sont pas remplacés par des données
inventées.

### 3. Construire la couche silver

Objectif : transformer les fichiers bruts disponibles en tables Parquet.

```powershell
.venv\Scripts\python.exe -m stress_hydrique build-silver
Get-ChildItem data\silver -File
Get-ChildItem data\quarantine -File
```

Résultat attendu : les tables météo, MODIS et pluviomètres disponibles sont écrites dans `data/silver`.
Les lignes agricoles détaillées sans clé géographique vont dans `data/quarantine` lorsque les fixtures
agricoles sont présentes.

### 4. Exécuter les tests

Objectif : valider les composants du Sprint 1 et du Sprint 2.

```powershell
$runTemp = "C:\Users\joy\Desktop\Stress_Hydrique\sprint2-tests-$([guid]::NewGuid().ToString())"
New-Item -ItemType Directory -Path $runTemp | Out-Null
.venv\Scripts\python.exe -m pytest tests --basetemp $runTemp
```

Résultat observé : `37 passed, 3 skipped, 1 warning`. Les trois tests ignorés concernent les fixtures
agricoles manquantes.

### 5. Vérifier le DAG sans Airflow

Objectif : vérifier la syntaxe Python sans écrire de `__pycache__`.

```powershell
.venv\Scripts\python.exe -c "from pathlib import Path; p=Path('orchestration/airflow/dags/stress_hydrique_dag.py'); compile(p.read_text(encoding='utf-8'), str(p), 'exec'); print('DAG syntax OK')"
```

### 6. Valider Airflow dans un environnement séparé

Objectif : vérifier l'import et l'affichage du DAG dans Airflow. Installer Airflow selon sa
documentation officielle et ses contraintes de versions, puis placer le fichier dans le dossier `dags`.

```powershell
airflow standalone
```

Dans l'interface Airflow, rechercher `stress_hydrique_mensuel`. Cette étape n'a pas été exécutée dans
l'environnement courant.

## D. Démonstration

1. Afficher `src/stress_hydrique/ingestion/bronze.py` et expliquer le sidecar `.meta.json`.
2. Lancer `python -m stress_hydrique --help`.
3. Lancer `stage-demo`, puis afficher `data/raw`.
4. Lancer `build-silver`, puis afficher les Parquet de `data/silver`.
5. Montrer `data/quarantine` si les données agricoles sont disponibles.
6. Montrer le DAG, le dictionnaire et l'ADR.
7. Présenter les tests et les validations Airflow encore manuelles.

## E. Checklist

- [x] Zone brute avec empreinte SHA-256 et provenance.
- [x] Départ incrémental avec recouvrement.
- [x] CLI et aide disponibles.
- [x] Démonstration hors ligne disponible.
- [x] Couche silver météo, MODIS, pluviomètres et agriculture.
- [x] Dictionnaire de données.
- [x] ADR des trois couches.
- [x] DAG syntaxiquement valide.
- [ ] DAG affiché et exécuté dans Airflow.
- [ ] Tables agricoles silver validées avec les fixtures officielles.

## F. Dépannage

- `ModuleNotFoundError` : exécuter `python -m pip install -e .` depuis la racine.
- Erreur `pytest` liée à `__pycache__` ou au dossier temporaire : utiliser `--basetemp` avec un dossier
  unique comme dans l'étape 4.
- Tables agricoles absentes : ajouter les deux fichiers officiels dans `tests/fixtures`.
- Airflow non installé : ne pas l'ajouter au venv principal ; utiliser un environnement séparé.
- `build-silver` ne crée pas une table vide : les tables sans données sont volontairement ignorées.
