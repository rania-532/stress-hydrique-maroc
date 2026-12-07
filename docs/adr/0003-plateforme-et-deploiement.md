# ADR-0003 : plateforme de données et déploiement

- **Statut** : proposée, tests Databricks à réaliser
- **Date** : 2026-11-23

## Décision proposée

Le pipeline Python/Parquet exécutable en local reste la référence. Databricks Free Edition est
optionnel pour le stockage et la gouvernance si les tests du Sprint 1 sont concluants. L'application
sera déployée en deux conteneurs : `web` pour nginx et le frontend, `api` pour FastAPI et les données
prêtes. Les images seront publiées sur Docker Hub.

L'hébergement envisagé est, par ordre de préférence, le serveur de l'école, un ordinateur avec tunnel,
puis un hébergeur gratuit limité à 512 Mo.

## Conséquences

La démonstration locale avec `docker compose up --build` devra toujours fonctionner sans internet.

## Résultats des tests Sprint 1

- Accès sortant aux API NASA : à tester dans Databricks Free Edition.
- Unity Catalog : à tester.
- Lignage : à vérifier après création d'une table.
