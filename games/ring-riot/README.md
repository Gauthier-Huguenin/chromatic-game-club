# Ring Riot

- **Author:** [Thomas Donadei](https://x.com/tdonadei)
- **Tested on:** Game Boy Color emulators PyBoy 2.7.0 and Binjgb. Physical play on a Chromatic remains unverified.
- **Tools:** GB Studio 4.3.2, GBDK-2020 4.5.0 and Node.js 26.8.2 for the command-line build. ModRetro Chromatic plugin 1.0.35 for the web preview.
- **Game language:** English

## The idea

A storm tore the roof off Harbor Gym. Box your way past eight rivals and win the Crown Circuit purse to save the gym where Coach Jo taught you to fight.

![Ace lands a Gold Rush uppercut on Titan in Crown Hall](capture.png)

## Play

Download [ring-riot.gbc](ring-riot.gbc) using GitHub’s **Download raw file** button. Open it in a Game Boy Color emulator with MBC5 support and battery saves enabled. For a ModRetro Chromatic, use a compatible writable cartridge that supports the 4 MiB ROM and 32 KiB of battery-backed RAM. The cartridge header specifies MBC5 with rumble, RAM and battery.

**Story** saves automatically after a win. Wait for **STORY SAVED** before switching off. Continue starts the next opponent at round one. Quitting mid-bout leaves the last win intact. **A loss ends the run and clears the save.** A draw lets you try again.

**Exhibition** lets you pick any opponent and starts you with a full Rush meter. It leaves Story progress alone.

## Controls

| Button | Action |
|---|---|
| Start (Enter in the plugin) | Begin or continue Story. Skip a story scene. Pause or resume a fight. |
| A (Z) | Advance, confirm or throw a jab. |
| B (X) | Choose Exhibition at the title, throw a cross or check the scorecard in your corner. |
| Left / Right | Pick an opponent in Exhibition or slip a punch in the direction of the arrow. |
| Down | Guard when the cue says GUARD. |
| Up + A | Throw a Gold Rush uppercut when the meter reads FULL. |
| Tap A and B | Get back up before the referee counts to ten. |
| Select (P in the plugin) | Read the rules at the title or quit a paused fight. |

When **OPEN** appears, release the D-pad and follow a jab with a cross. Each bout lasts up to three rounds. Three knockdowns of the same boxer in one round end the bout by TKO. Between rounds, Coach Jo adjusts his advice to your opponent and how you fought.

## Build

### In GB Studio

1. Install [GB Studio 4.3.2](https://github.com/chrismaltby/gb-studio/releases/tag/v4.3.2) and open `src/project.gbsproj`. Keep the bundled engine plugin in `src/plugins/ring-riot/`.
2. Choose **File → Export As → Export ROM**. The project is configured for Game Boy Color.
3. The ROM is in `src/build/rom/`. Rename it to `ring-riot.gbc` to replace the game in this folder.

### Command line

The following commands rebuild the game on macOS with GB Studio 4.3.2, GBDK-2020 4.5.0 and Node.js 26.8.2. Set `GB_STUDIO_ROOT` to the CLI distribution folder containing `out/cli/gb-studio-cli.js` and its resources. The Chromatic plugin’s `toolchain_doctor` reports the CLI path.

Run these commands from `games/ring-riot/`.

```sh
clean=$(mktemp -d)
cp -R src "$clean/src"
cd "$clean"
export TMPDIR="$(mktemp -d /tmp/riot-gbs.XXXXXX)"
node "$GB_STUDIO_ROOT/out/cli/gb-studio-cli.js" --version
node "$GB_STUDIO_ROOT/out/cli/gb-studio-cli.js" make:rom "$PWD/src/project.gbsproj" "$PWD/ring-riot.gbc" --verbose
```

The resulting `ring-riot.gbc` is in the temporary folder. GB Studio generates a save signature at build time, so the signature and ROM checksum can differ between builds.

### Source and tests

The launch scene calls `ring_riot` in `src/plugins/ring-riot/engine/src/boxing.c`. The plugin also handles animation, music, refereeing, coaching and Story checkpoints. The generated tile banks are included. To change the artwork, edit the scripts in `src/art/`. From `src/`, run `python3 -B art/build.py` with Python 3.13.12 and Pillow 12.3.0, then copy `art/title.png` to `assets/backgrounds/title.png`.

From `games/ring-riot/`, run `sh src/tests/run.sh` with a C11 compiler to check the rules and save system. Run `python3 src/tests/checkpoints.py` with PyBoy 2.7.0 to replay two wins, restart from cartridge memory and verify that a knockout clears the run. Pass a rebuilt ROM path as the first argument to test that file.

The game is [MIT licensed](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md) for the template assets, engine and libraries.
