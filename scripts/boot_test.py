#!/usr/bin/env python3
"""Boot every game ROM in an emulator and save a screenshot to boot/."""
import sys
from pathlib import Path

from pyboy import PyBoy

ROOT = Path(__file__).resolve().parent.parent


def main():
    out = ROOT / "boot"
    out.mkdir(exist_ok=True)
    failed = False
    for rom in sorted((ROOT / "games").glob("*/*.gb*")):
        if rom.suffix not in (".gb", ".gbc"):
            continue
        name = rom.parent.name
        try:
            emulator = PyBoy(str(rom), window="null")
            for _ in range(600):
                emulator.tick()
            image = emulator.screen.image.convert("RGB")
            emulator.stop(save=False)
        except Exception as error:
            print(f"{name}: crashed ({error})")
            failed = True
            continue
        image.save(out / f"{name}.png")
        if len(image.getcolors(maxcolors=65536) or [0, 0]) < 2:
            print(f"{name}: blank screen after 10 seconds")
            failed = True
        else:
            print(f"{name}: boots")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
