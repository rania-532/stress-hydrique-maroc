# ADR-0002 : cible de prédiction, scénario A avec secours B

- **Statut** : acceptée sous réserve du critère n°4 du ticket S1-07
- **Date** : 2026-11-23

## Contexte

Les données ouvertes ne fournissent pas de rendement par région. Le jeu MODIS apporte des mesures de
végétation par point et par zone.

## Décision

Le scénario A prédit l'anomalie de NDVI du mois suivant par zone. Le scénario B, utilisé comme secours,
prédit le SPI du mois suivant. Les deux scénarios utilisent le même pipeline, la même API et le même site.

## Conséquences

- La climatologie, correspondant à une anomalie nulle, sera comparée à la persistance.
- Le résultat du test manuel AppEEARS du ticket S1-07 doit compléter cette décision.
- En cas d'échec de l'automatisation AppEEARS, le jeu sera figé par demandes manuelles ou le scénario B
  sera retenu.

## Validation des membres

- Personne 1 : à signer
- Personne 2 : à signer
- Personne 3 : à signer
