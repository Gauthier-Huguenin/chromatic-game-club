# Feux de marée

- **Auteur** · [Le PLOUTOS](https://x.com/leploutos)
- **Testé sur** · Émulateur Game Boy Color (PyBoy 2.7.0) et simulateur Web du plugin ModRetro Chromatic (Binjgb)
- **Outils** · GB Studio 4.3.2, GBDK-2020 4.5.0 et Node.js 24.14.0 pour la compilation en ligne de commande. Plugin ModRetro Chromatic 1.0.35 pour l’aperçu Web.

## Le principe

Le phare s’est éteint. Explore les quais de nuit, récupère les trois feux et rejoins le phare pour guider les bateaux vers le port.

## Commandes

| Bouton | Action |
|---|---|
| Croix directionnelle (flèches dans le simulateur Web) | Se déplacer |
| A (Z dans le simulateur Web) | Avancer dans les dialogues ou ramasser un feu. Place-toi à côté du feu et tourne-toi vers lui. |
| Start (Entrée dans le simulateur Web) | Rejouer depuis l’écran de victoire |

## Compiler

### Dans GB Studio

1. Installe [GB Studio 4.3.2](https://github.com/chrismaltby/gb-studio/releases/tag/v4.3.2) et ouvre `src/project.gbsproj`.
2. Choisis **File → Export As → Export ROM**. Le projet est déjà réglé pour la Game Boy Color.
3. Récupère la ROM dans `src/build/rom/`. Renomme-la `feux-de-maree.gbc` si tu remplaces la ROM à la racine du dossier du jeu.

### En ligne de commande

Les commandes ci-dessous ont servi à recompiler la ROM sur macOS. Utilise la CLI de GB Studio **4.3.2** avec son moteur et ses outils GBDK-2020 **4.5.0**, ainsi que Node.js **24.14.0**. Renseigne `GB_STUDIO_ROOT` avec le dossier de la distribution CLI de GB Studio qui contient `out/cli/gb-studio-cli.js` et ses ressources. Dans une installation du plugin ModRetro Chromatic, `toolchain_doctor` indique le chemin de cette CLI.

Depuis le dossier `games/feux-de-maree` :

```sh
dossier_propre=$(mktemp -d)
cp -R src "$dossier_propre/src"
cd "$dossier_propre"
export TMPDIR="$(mktemp -d /tmp/feux-gbs.XXXXXX)"
node "$GB_STUDIO_ROOT/out/cli/gb-studio-cli.js" --version
node "$GB_STUDIO_ROOT/out/cli/gb-studio-cli.js" make:rom "$PWD/src/project.gbsproj" "$PWD/feux-de-maree.gbc" --verbose
```

La commande produit `feux-de-maree.gbc` dans le dossier temporaire. Le code du jeu est éditable dans GB Studio. Les scripts du port, des feux et de la victoire sont dans `src/project/scenes/` et les images dans `src/assets/`.

Le jeu est sous [licence MIT](LICENSE). Les composants tiers utilisés pour la ROM et l’interface sont crédités dans les [notices](THIRD_PARTY_NOTICES.md).
