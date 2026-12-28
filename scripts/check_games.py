#!/usr/bin/env python3
"""Vérifie que chaque dossier de games/ est complet et que sa ROM est plausible."""
import re
import sys
from pathlib import Path

GAMES = Path(__file__).resolve().parent.parent / "games"


def check_rom(path):
    data = path.read_bytes()
    if len(data) < 32768 or len(data) % 16384:
        return "taille de ROM invalide"
    checksum = 0
    for byte in data[0x134:0x14D]:
        checksum = (checksum - byte - 1) & 0xFF
    if checksum != data[0x14D]:
        return "en-tête de ROM invalide (somme de contrôle)"
    return None


def check_game(folder):
    errors = []
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name):
        errors.append("nom de dossier : minuscules, chiffres et tirets")
    for name in ("README.md", "LICENSE"):
        if not (folder / name).is_file():
            errors.append(f"{name} manquant")
    if not any((folder / "src").glob("*")):
        errors.append("dossier src/ vide ou manquant")
    if not any((folder / f"capture.{ext}").is_file() for ext in ("png", "gif")):
        errors.append("capture.png ou capture.gif manquante")
    roms = [p for p in folder.iterdir() if p.suffix in (".gb", ".gbc") and p.is_file()]
    if not roms:
        errors.append("aucun fichier .gbc ou .gb")
    errors += [f"{rom.name} : {err}" for rom in roms if (err := check_rom(rom))]
    return errors


def main():
    games = sorted(p for p in GAMES.iterdir() if p.is_dir() and p.name != "_modele")
    failed = False
    for game in games:
        for error in check_game(game):
            failed = True
            print(f"{game.name} : {error}")
    print(f"{len(games)} jeu(x) vérifié(s)" + (", à corriger" if failed else ", tout est bon"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
