# Règles de contribution
 
## 1. Avant de commencer (une seule fois par personne)
 
```bash
git config user.name  "Prénom Nom"
git config user.email "email-utilisé-sur-github@exemple.com"
```
 
Votre nom doit apparaître dans l'historique : c'est la preuve de ce que chacun a fait.
Créez votre venv et installez les outils (voir README), puis `pre-commit install` (deux commandes).
 
## 2. Un ticket = une branche = une pull request
 
1. Prendre un ticket dans GitHub Projects (colonne « À faire »), se l'assigner, le passer en « En cours ».
2. Mettre `main` à jour, puis créer la branche :
   ```bash
   git switch main && git pull
   git switch -c feat/S2-05-silver-tables
   ```
3. Travailler par **petits commits** (un commit = une idée complète qui passe les tests).
4. Pousser souvent : `git push -u origin feat/S2-05-silver-tables`.
5. Ouvrir la pull request (modèle fourni), demander une relecture à une personne qui tient **un autre rôle**.
6. Après approbation et CI verte : fusion avec **« Create a merge commit »** (pas « squash »), puis supprimer la branche.
 
### Nom des branches
 
`<type>/<ID-du-ticket>-<mots-clés>` en minuscules, sans accents. Exemples :
`feat/S1-04-clients-meteo`, `fix/S3-03-biais-pluie`, `test/S3-05-anti-fuite`, `docs/S2-06-dictionnaire`,
`chore/S1-01-init-depot`, `ci/S1-09-workflow-ci`.
 
## 3. Messages de commit (Conventional Commits, en français)
 
```
type(portée): description à l'impératif, sans point final, 72 caractères maximum
 
Corps facultatif : pourquoi ce changement (pas comment).
 
Refs: S2-05
```
 
| Type | Quand |
|---|---|
| `feat` | nouvelle fonctionnalité |
| `fix` | correction d'un défaut |
| `test` | ajout ou modification de tests seulement |
| `docs` | documentation seulement |
| `refactor` | réorganisation sans changer le comportement |
| `chore` | outillage, dépendances, configuration |
| `ci` | GitHub Actions, pre-commit |
| `data` | configuration des données : zones, registre des sources |
| `build` | Docker, empaquetage |
 
Portées usuelles : `ingestion`, `parsers`, `silver`, `gold`, `quality`, `spi`, `ml`, `api`, `front`, `docker`, `nginx`, `ci`, `docs`.
 
Exemples : `feat(parsers): lit les fichiers Excel de pluie par année hydrologique`,
`test(quality): vérifie que 0 mm et manquant sont distingués`, `fix(gold): calcule la normale sur l'apprentissage seulement`.
 
## 4. Relecture
 
- Le relecteur vérifie : tests présents, noms clairs, pas de secret, pas de donnée lourde, documentation à jour.
- Commentaires constructifs et précis ; l'auteur répond ou corrige, puis redemande une relecture.
- Une PR relit au maximum ~400 lignes : au-delà, la découper.
 
## 5. Lire l'historique
 
```bash
git log --graph --oneline --decorate --all          # branches et fusions
git log --first-parent --format="%h %an %ad %s" --date=short main   # une ligne par PR fusionnée
git shortlog -sn --no-merges                         # nombre de commits par personne
git log --author="Prénom" --oneline                  # ce qu'a fait une personne
git blame src/stress_hydrique/ml/train.py            # qui a écrit chaque ligne
```
 
## 6. Erreurs courantes
 
| Problème | Solution |
|---|---|
| Commit sur `main` par erreur (pas encore poussé) | `git switch -c feat/…` puis `git switch main && git reset --hard origin/main` |
| Mauvais message de commit (pas encore poussé) | `git commit --amend` |
| Commit à annuler (déjà poussé) | `git revert <hash>` (ne jamais réécrire l'historique partagé) |
| Conflit lors de la mise à jour | `git fetch && git rebase origin/main`, résoudre, `git add`, `git rebase --continue` |
| Secret commité par erreur | Changer immédiatement le secret chez le fournisseur, puis prévenir l'équipe |
| Gros fichier commité | Le retirer avec un nouveau commit ; demander de l'aide avant toute réécriture d'historique |
 
## 7. Versions
 
Après chaque sprint validé : `git tag -a v0.N.0 -m "Sprint N"` puis `git push origin v0.N.0`.
Une étiquette `v*` déclenche la publication des images Docker.
