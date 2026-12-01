## Ticket
Closes #<numéro de l'issue> (ex. S2-05)
 
## Ce que fait cette PR
<!-- 2 à 4 lignes : quoi et pourquoi -->
 
## Comment le vérifier
```bash
pytest tests/test_xxx.py
```
 
## Liste de contrôle (à cocher avant de demander une relecture)
- [ ] `ruff check src tests` et `ruff format --check src tests` passent
- [ ] `pytest` passe (nouveaux tests ajoutés pour le nouveau code)
- [ ] Aucun secret, aucun fichier de données lourd dans le commit
- [ ] Documentation mise à jour (README, docs/, dictionnaire de données, registre des sources)
- [ ] Le titre de la PR suit la convention : `type(portée): description`
 
## Relecture
Relecteur attendu : une personne qui tient **un autre rôle** que l'auteur.
