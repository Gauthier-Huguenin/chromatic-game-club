# Tide Lights (*Feux de marée*)

- **Author:** [Le PLOUTOS](https://x.com/leploutos)
- **Tested on:** Game Boy Color emulator (PyBoy 2.7.0) and the web simulator of the ModRetro Chromatic plugin (Binjgb). Not yet on a real console.
- **Tools:** GB Studio 4.3.2, GBDK-2020 4.5.0 and Node.js 24.14.0 for command-line builds. ModRetro Chromatic plugin 1.0.35 for the web preview.
- **Game language:** French

## The idea

The lighthouse has gone dark. Explore the docks at night, collect the three lights and reach the lighthouse to guide the boats home.

## Controls

| Button | Action |
|---|---|
| D-pad (arrow keys in the web simulator) | Move |
| A (Z in the web simulator) | Advance dialogue or pick up a light. Stand next to it and face it. |
| Start (Enter in the web simulator) | Play again from the victory screen |

## Build

### In GB Studio

1. Install [GB Studio 4.3.2](https://github.com/chrismaltby/gb-studio/releases/tag/v4.3.2) and open `src/project.gbsproj`.
2. Choose **File → Export As → Export ROM**. The project is already set to Game Boy Color.
3. The ROM is in `src/build/rom/`. Rename it to `feux-de-maree.gbc` to replace the one in the game folder.

### Command line

These commands were used to rebuild the ROM on macOS. Use the GB Studio **4.3.2** CLI with its engine, GBDK-2020 **4.5.0** and Node.js **24.14.0**. Set `GB_STUDIO_ROOT` to the folder of the CLI distribution that contains `out/cli/gb-studio-cli.js` and its resources. With the ModRetro Chromatic plugin, `toolchain_doctor` shows that path.

From `games/feux-de-maree`:

```sh
clean=$(mktemp -d)
cp -R src "$clean/src"
cd "$clean"
export TMPDIR="$(mktemp -d /tmp/feux-gbs.XXXXXX)"
node "$GB_STUDIO_ROOT/out/cli/gb-studio-cli.js" --version
node "$GB_STUDIO_ROOT/out/cli/gb-studio-cli.js" make:rom "$PWD/src/project.gbsproj" "$PWD/feux-de-maree.gbc" --verbose
```

This produces `feux-de-maree.gbc` in the temporary folder. Edit the game in GB Studio: the scripts for the harbour, the lights and the victory are in `src/project/scenes/`, the images in `src/assets/`.

The game is [MIT licensed](LICENSE). Third-party parts used in the ROM and interface are credited in the [notices](THIRD_PARTY_NOTICES.md).
