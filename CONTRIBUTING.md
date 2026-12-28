# Proposer un jeu

1. Fais une copie (fork) du dépôt et crée une branche.
2. Copie `games/_modele/` vers `games/nom-de-ton-jeu/` (minuscules, chiffres et tirets).
3. Ajoute :
   - `README.md` : la notice remplie
   - `src/` : ton code source
   - le jeu compilé (`.gbc` ou `.gb`)
   - `capture.png` ou `capture.gif`
   - `LICENSE` : la licence de ton jeu (MIT si tu hésites)
4. Vérifie avec `python3 scripts/check_games.py`.
5. Ouvre une PR (demande d'ajout), une seule par jeu.

## Règles

- **Original :** pas de ROM du commerce, ni de personnages, images ou musiques sous droits sans autorisation.
- **Ton dossier seulement :** une PR de jeu ne modifie pas les autres jeux.
- **Testé :** précise si tu l'as essayé sur une vraie console ou seulement sur émulateur.
- **Tout public et bienveillant.**

Après acceptation, ton jeu est ajouté au tableau de la page d'accueil.
