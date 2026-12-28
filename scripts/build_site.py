#!/usr/bin/env python3
"""Build the static Chromatic Game Club web arcade into _site/ (or --out DIR)."""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAMES_DIR = ROOT / "games"
WEB_DIR = ROOT / "web"
REPO_URL = "https://github.com/Gauthier-Huguenin/chromatic-game-club"


def strip_md_inline(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_`]", "", text)
    return " ".join(text.split())


def parse_author(line: str):
    m = re.search(r"\[([^\]]+)\]\(([^)]+)\)", line)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return strip_md_inline(line), ""


def parse_controls(notes: str):
    m = re.search(r"^## Controls\s*\n(.*?)(?:\n## |\Z)", notes, re.M | re.S)
    if not m:
        return []
    rows = []
    for raw in m.group(1).splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        if set(cells[0]) <= {"-", ":", " "} or cells[0].lower() == "button":
            continue
        rows.append({"button": strip_md_inline(cells[0]), "action": strip_md_inline(cells[1])})
    return rows


def parse_game(folder: Path):
    notes = (folder / "README.md").read_text(encoding="utf-8", errors="replace")
    title_m = re.search(r"^# (.+)$", notes, re.M)
    author_m = re.search(r"^- \*\*Author:\*\*(.+)$", notes, re.M)
    lang_m = re.search(r"^- \*\*Game language:\*\*(.+)$", notes, re.M)
    idea_m = re.search(r"^## The idea\s*\n\s*(.+?)(?:\n\s*\n|\n##|\Z)", notes, re.M | re.S)

    roms = sorted(p for p in folder.iterdir() if p.suffix in (".gbc", ".gb") and p.is_file())
    if not roms:
        return None
    rom = roms[0]

    capture = None
    for ext in ("gif", "png"):
        cand = folder / f"capture.{ext}"
        if cand.is_file():
            capture = cand
            break

    author_name, author_url = parse_author(author_m.group(1)) if author_m else ("Unknown", "")
    title = strip_md_inline(title_m.group(1)) if title_m else folder.name
    summary = strip_md_inline(idea_m.group(1)) if idea_m else ""
    language = strip_md_inline(lang_m.group(1)) if lang_m else ""

    return {
        "slug": folder.name,
        "title": title,
        "author": author_name,
        "authorUrl": author_url,
        "language": language,
        "summary": summary,
        "controls": parse_controls(notes),
        "rom": f"games/{folder.name}/{rom.name}",
        "romName": rom.name,
        "romSize": rom.stat().st_size,
        "capture": f"games/{folder.name}/{capture.name}" if capture else "",
        "repoUrl": f"{REPO_URL}/tree/main/games/{folder.name}",
        "_romPath": rom,
        "_capturePath": capture,
    }


def build(out_dir: Path):
    if out_dir.exists():
        shutil.rmtree(out_dir)
    shutil.copytree(WEB_DIR, out_dir)

    games_out = out_dir / "games"
    games_out.mkdir(parents=True, exist_ok=True)

    catalog = []
    for folder in sorted(GAMES_DIR.iterdir()):
        if not folder.is_dir() or folder.name == "_template" or not (folder / "README.md").is_file():
            continue
        info = parse_game(folder)
        if not info:
            continue
        dest = games_out / folder.name
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(info.pop("_romPath"), dest / info["romName"])
        cap_path = info.pop("_capturePath")
        if cap_path:
            shutil.copy2(cap_path, dest / cap_path.name)
        catalog.append(info)

    (out_dir / "games.json").write_text(
        json.dumps({"repoUrl": REPO_URL, "games": catalog}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built site in {out_dir} with {len(catalog)} game(s).")


def main():
    parser = argparse.ArgumentParser(description="Build the Chromatic Game Club static web arcade.")
    parser.add_argument("--out", default="_site", help="Output directory (default: _site)")
    args = parser.parse_args()
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    build(out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
