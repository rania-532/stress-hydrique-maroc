# Fiche du modèle — Stress hydrique au Maroc

## Usage prévu

Les modèles estiment la valeur du mois suivant pour cinq zones noyau. Le
scénario A prédit l'anomalie NDVI ; le scénario B prédit le SPI3. Les sorties
sont des indicateurs d'aide à l'interprétation, pas des décisions automatisées.

## Données et période

Les variables combinent les observations Gold issues de MODIS, de la pluie et
de la météo. Les résultats définitifs doivent être recopiés depuis les fichiers
`models/*_metrics.json` produits par l'entraînement complet. La période exacte,
le nombre de mois train/validation/test et les sources météo doivent rester
traçables dans ces fichiers et dans `docs/results.md`.

## Méthode d'évaluation

Trois candidats sont comparés : Ridge, Random Forest et HistGradientBoosting.
Le meilleur RMSE de validation est retenu, puis réentraîné sur train +
validation. L'évaluation finale est faite sur le jeu de test et comparée à la
persistance et à la climatologie.

## Résultats et traçabilité

Les métriques publiées dans [results.md](./results.md) sont les valeurs
observées du sprint précédent. Après le nouvel entraînement, chaque ligne doit
être vérifiée contre le champ `test` du fichier métrique correspondant :

```text
models/<zone>_A_metrics.json
models/<zone>_B_metrics.json
```

## Variables importantes

Les importances par permutation sont produites dans le champ
`feature_importance` de chaque fichier métrique. Elles doivent être recopiées
ici uniquement après l'entraînement final, sans inventer de classement global.

## Limites connues

- La période d'apprentissage et le test sont limités aux données disponibles.
- La couverture MODIS et le nombre de pixels peuvent varier selon les zones.
- Les sources de pluie ne sont pas équivalentes et peuvent introduire un biais.
- Les épisodes extrêmes peu représentés sont difficiles à prévoir.
- Une prévision ne remplace pas une mesure terrain ni une décision d'expert.
