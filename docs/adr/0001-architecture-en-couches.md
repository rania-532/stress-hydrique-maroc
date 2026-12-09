# ADR-0001 : architecture en trois couches

- **Statut** : acceptée
- **Date** : 2026-11-23

## Contexte

Les sources sont hétérogènes et leur qualité varie. Le pipeline doit être rejouable et permettre de
prouver l'origine de chaque résultat.

## Décision

Le projet utilise trois couches :

- `data/raw` : zone brute, copie fidèle et fiche de provenance ;
- `data/silver` : données nettoyées et harmonisées en Parquet ;
- `data/gold` : jeu de données mensuel par zone destiné à l'analyse et aux modèles.

Les lignes inexploitables vont dans `data/quarantine`. La zone brute n'est jamais modifiée ; une
correction se fait en rejouant la transformation vers silver.

## Conséquences

Chaque transformation est testée. Un changement de format d'une source reste limité à son parseur et
les rapports de qualité s'exécutent sur la couche silver.
