#!/usr/bin/env python3
"""Check that every folder in games/ is complete and its ROM looks valid."""
import re
import sys
from pathlib import Path

GAMES = Path(__file__).resolve().parent.parent / "games"


def check_rom(path):
    data = path.read_bytes()
    if len(data) < 32768 or len(data) % 16384:
        return "invalid ROM size"
    checksum = 0
    for byte in data[0x134:0x14D]:
        checksum = (checksum - byte - 1) & 0xFF
    if checksum != data[0x14D]:
        return "invalid ROM header (checksum)"
    return None


def check_game(folder):
    errors = []
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name):
        errors.append("folder name: lowercase letters, digits and hyphens")
    for name in ("README.md", "LICENSE"):
        if not (folder / name).is_file():
            errors.append(f"missing {name}")
    if not any((folder / "src").glob("*")):
        errors.append("src/ is empty or missing")
    if not any((folder / f"capture.{ext}").is_file() for ext in ("png", "gif")):
        errors.append("missing capture.png or capture.gif")
    roms = [p for p in folder.iterdir() if p.suffix in (".gb", ".gbc") and p.is_file()]
    if not roms:
        errors.append("no .gbc or .gb file")
    errors += [f"{rom.name}: {err}" for rom in roms if (err := check_rom(rom))]
    return errors


def main():
    games = sorted(p for p in GAMES.iterdir() if p.is_dir() and p.name != "_template")
    failed = False
    for game in games:
        for error in check_game(game):
            failed = True
            print(f"{game.name}: {error}")
    print(f"{len(games)} game(s) checked" + (", please fix the errors" if failed else ", all good"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
