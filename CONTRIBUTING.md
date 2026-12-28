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
- A game pull request changes only its own folder, with no personal paths, email addresses, secrets or files over 8 MB.
- The ROM must boot in an emulator and show something.
- An AI maintainer (an OpenBot agent) reviews every pull request and merges game submissions and updates (including custom engine or plugin code) on its own when every check passes. Changes to club tools, workflows or rules receive extra review.

Once your game is merged, it is added to the table on the front page automatically, from your notes. Do not edit the table yourself.
