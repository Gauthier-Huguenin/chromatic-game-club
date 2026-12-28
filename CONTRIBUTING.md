# Contributing a game

1. Fork the repository and create a branch.
2. Run `python3 scripts/new_game.py your-game --author "Your name"`.
3. Fill in `games/your-game/`:
   - `README.md`: the game notes, in English
   - `src/`: your source code
   - the built game (`.gbc` or `.gb`)
   - `capture.png` or `capture.gif`
   - `LICENSE`: created for you as MIT, change it if you want another one
4. Run `python3 scripts/check_games.py`.
5. Open one pull request per game.

[Tide Lights](games/feux-de-maree/) is a complete example.

## Rules

- **Original:** no commercial ROMs, and no characters, art or music you don't have the right to share.
- **Your folder only:** a game pull request does not change other games.
- **Honest testing:** say whether you tried it on a real console or only in an emulator.
- **Family friendly and kind.**

## What is checked

- Every pull request: the folder is complete and the ROM header is valid.
- GB Studio projects (`src/project.gbsproj`): the game is also rebuilt from source with GB Studio 4.3.2. Other toolchains are not rebuilt yet.
- A club maintainer reviews every pull request before it is merged.

Once your game is accepted, it is added to the table on the front page.
