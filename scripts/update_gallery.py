#!/usr/bin/env python3
"""Rebuild the games table in README.md. --check only reports if it is out of date."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- games:start -->", "<!-- games:end -->"
ARCADE_URL = "https://gauthier-huguenin.github.io/chromatic-game-club/"


def clean(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]*>", "", text)
    return " ".join(text.replace("|", "/").split())


def row(folder):
    notes = (folder / "README.md").read_text(encoding="utf-8", errors="replace")
    title = re.search(r"^# (.+)$", notes, re.M)
    author = re.search(r"^- \*\*Author:\*\*(.+)$", notes, re.M)
    idea = re.search(r"^## The idea\s*\n\s*(.+?)(?:\n\s*\n|\n##|\Z)", notes, re.M | re.S)
    name = clean(title.group(1)) if title else folder.name
    summary = clean(idea.group(1)) if idea else ""
    if len(summary) > 160:
        summary = summary[:157].rsplit(" ", 1)[0] + "..."
    play_link = f"[Play]({ARCADE_URL}#{folder.name})"
    return f"| [{name}](games/{folder.name}/) | {play_link} | {clean(author.group(1)) if author else ''} | {summary} |"


def main():
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    folders = sorted(p for p in (ROOT / "games").iterdir() if p.name != "_template" and (p / "README.md").is_file())
    table = "\n".join(["| Game | Play | Author | Description |", "|---|---|---|---|", *map(row, folders)])
    head, rest = text.split(START, 1)
    updated = f"{head}{START}\n{table}\n{END}{rest.split(END, 1)[1]}"
    if "--check" in sys.argv:
        return 1 if updated != text else 0
    readme.write_text(updated, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
