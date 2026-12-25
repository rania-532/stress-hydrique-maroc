# Annexes opérationnelles

## Pense-bête Git

```bash
git status
git diff
git diff --staged
git switch -c feat/mon-ticket
git add <fichiers>
git commit -m "type(scope): description" -m "Refs: Sx-yy"
git fetch && git rebase origin/main
git push -u origin feat/mon-ticket
git log --graph --oneline --decorate --all
git tag -a v1.0.0 -m "Sprint 6" && git push origin v1.0.0
```

Ne jamais utiliser `git add .` dans un dépôt contenant des changements d'une
autre tâche. Ajouter explicitement les fichiers du ticket.

## Versions de vérification

| Outil | Version attendue |
|---|---|
| Python | 3.12 |
| Node | 22 |
| pytest | Voir `requirements-dev.txt` |
| ruff | Voir `requirements-dev.txt` |
| nginx | Image `nginx-unprivileged:stable-alpine` |

Les versions Python et frontend sont sélectionnées par les fichiers de
dépendances et `frontend/package-lock.json`. Toute mise à jour doit être testée
dans une pull request.

## Glossaire minimal

- **Bronze/raw** : copie fidèle de la donnée reçue.
- **Silver** : données nettoyées et harmonisées.
- **Gold** : données mensuelles prêtes pour l'analyse et le modèle.
- **SPI** : indice de pluie ; une valeur négative indique une période plus sèche.
- **Skill** : `1 - erreur_modèle / erreur_référence` ; positif signifie mieux.
- **Fuite du futur** : utilisation d'une information indisponible à la date de prédiction.
- **Promotion** : décision de publier seulement un modèle meilleur que les références.
- **ADR** : décision d'architecture documentée avec ses raisons.

## Checklist finale

- [ ] Les tests Python, Ruff et la CI passent sur `main`.
- [ ] `python -m stress_hydrique demo` passe sur les fixtures ou les données complètes.
- [ ] Aucun échec critique dans `reports/quality_report.json`.
- [ ] Les scénarios A et B sont évalués pour toutes les zones retenues.
- [ ] `docs/results.md` contient les chiffres issus des fichiers `models/*_metrics.json`.
- [ ] `docs/model_card.md` décrit les limites et les variables importantes réellement observées.
- [ ] Les audits secrets, dépendances et images sont exécutés ou explicitement reportés dans `docs/security.md`.
- [ ] Le déploiement local est vérifié avec `docker compose ps` et le smoke test.
- [ ] La revue de pull request est terminée avant le tag `v1.0.0`.
