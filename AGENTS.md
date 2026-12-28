# Instructions for Codex and other coding agents

This is the Chromatic Game Club: original Game Boy / Game Boy Color games, one folder per game.

## Adding a game

- Start with `python3 scripts/new_game.py <folder-name> --author "<name>"`. Folder names use lowercase letters, digits and hyphens.
- Read `CONTRIBUTING.md`. `games/feux-de-maree/` is a complete example.
- Change only your game's folder.
- Write notes, comments and the pull request in English. The game itself can be in any language.
- Put everything needed to rebuild the game in `src/`, and give exact tool versions.
- `capture.png` or `capture.gif` must come from the real game.

## Before opening a pull request

- Rebuild the game from a clean copy of `src/`.
- Run `python3 scripts/check_games.py`.
- Only claim tests you actually ran. Say "emulator" unless a real console was used.
- Do not include secrets, personal paths, build caches or third-party content without permission. Credit third-party parts in `THIRD_PARTY_NOTICES.md`.
- Commit with a GitHub `noreply` email address.
- Do not merge your own pull request.
