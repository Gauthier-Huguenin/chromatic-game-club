# Chromatic Game Club

**A club started by [Le PLOUTOS](https://x.com/leploutos) and [Thomas Donadei](https://x.com/tdonadei).**

We build original Game Boy Color games with Codex for the ModRetro Chromatic and share them. One repository, one folder per game.

**[▶ Play all games in your browser](https://gauthier-huguenin.github.io/chromatic-game-club/)** · **[+ Add your game in 10 min](#add-your-game)**

## Games

<!-- games:start -->
| Game | Play | Author | Description |
|---|---|---|---|
| [Tide Lights (*Feux de marée*)](games/feux-de-maree/) | [Play](https://gauthier-huguenin.github.io/chromatic-game-club/#feux-de-maree) | [Le PLOUTOS](https://x.com/leploutos) | The lighthouse has gone dark. Explore the docks at night, collect the three lights and reach the lighthouse to guide the boats home. |
| [Ring Riot](games/ring-riot/) | [Play](https://gauthier-huguenin.github.io/chromatic-game-club/#ring-riot) | [Thomas Donadei](https://x.com/tdonadei) | A storm tore the roof off Harbor Gym. Box your way past eight rivals and win the Crown Circuit purse to save the gym where Coach Jo taught you to fight. |
<!-- games:end -->

## Play

- **In your browser:** open the [Chromatic Game Club Web Arcade](https://gauthier-huguenin.github.io/chromatic-game-club/) (keyboard, touch, gamepad, battery saves supported).
- **On a ModRetro Chromatic:** open a game folder in [`games/`](games/), download its `.gbc` or `.gb` file, and flash it onto a programmable cartridge.

## Add your game

### Build your first game with Codex in 10 minutes

Paste this prompt into Codex (replace the bracketed placeholders):

```text
Fork and clone https://github.com/Gauthier-Huguenin/chromatic-game-club,
then build and submit an original Game Boy Color game via a pull request.

Read AGENTS.md, CONTRIBUTING.md, and games/feux-de-maree/ first.
Game idea: [1-2 SENTENCES ABOUT YOUR GAME]
Author: [YOUR NAME AND X/GITHUB LINK]

Steps:
1. Create a new branch and run:
   python3 scripts/new_game.py <game-slug> --author "<your-name>"
2. Build a small, playable original GBC game in games/<game-slug>/src/
   (GB Studio 4.3.2 or GBDK-2020) and export the ROM (.gbc) to
   games/<game-slug>/<game-slug>.gbc.
3. Take a real screenshot or GIF from the running game as capture.png
   or capture.gif, and fill in README.md (in English) with exact build
   steps and controls.
4. Rebuild from a clean copy of src/ and run:
   python3 scripts/check_games.py
5. Touch only games/<game-slug>/, include no secrets, personal paths,
   or unlicensed third-party assets, commit with a GitHub noreply email,
   and open a pull request to main without merging it.
```

Once your pull request passes the automated checks and AI review, it is merged automatically and published to the web arcade.

### Manual setup

```sh
python3 scripts/new_game.py my-game --author "Your name"
```

Read the [contributing guide](CONTRIBUTING.md), then open a pull request. Beginners welcome. Games can be in any language; please write their notes in English.

## License

The club's tools, web arcade and templates are [MIT licensed](LICENSE). The bundled emulator ([binjgb](web/vendor/binjgb/LICENSE)) is MIT licensed. Each game has its own license in its folder.

*Community project, not affiliated with OpenAI or ModRetro.*
