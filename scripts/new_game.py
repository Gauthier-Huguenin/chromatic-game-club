#!/usr/bin/env python3
"""Create games/<name>/ from the template."""
import argparse
import datetime
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="folder name, e.g. space-cat")
    parser.add_argument("--author", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.name):
        sys.exit("Folder name: lowercase letters, digits and hyphens only.")
    folder = ROOT / "games" / args.name
    if folder.exists():
        sys.exit(f"games/{args.name} already exists.")

    (folder / "src").mkdir(parents=True)
    notes = (ROOT / "games" / "_template" / "README.md").read_text(encoding="utf-8")
    title = args.name.replace("-", " ").title()
    notes = notes.replace("# Game name", f"# {title}", 1)
    notes = notes.replace("your name and link", args.author, 1)
    (folder / "README.md").write_text(notes, encoding="utf-8")

    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    start = license_text.index("Permission is hereby granted")
    year = datetime.date.today().year
    (folder / "LICENSE").write_text(
        f"MIT License\n\nCopyright (c) {year} {args.author}\n\n{license_text[start:]}",
        encoding="utf-8",
    )
    print(f"Created games/{args.name}/. Add your source, ROM and capture, then run:")
    print("  python3 scripts/check_games.py")


if __name__ == "__main__":
    main()
