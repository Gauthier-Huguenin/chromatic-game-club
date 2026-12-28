#!/usr/bin/env python3
"""Gate a pull request: check_pr.py <base> <head>. Reads git objects only, runs nothing.

errors: the PR must be fixed. needs_human: fine, but a maintainer decides.
"""
import json
import re
import subprocess
import sys

GAME_PATH = re.compile(r"games/([a-z0-9]+(?:-[a-z0-9]+)*)/(.+)")
LEAKS = {
    "personal path": rb"/Users/[^/\s\"']+/|/home/[^/\s\"']+/|[A-Z]:\\Users\\",
    "secret token": rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9_-]{32,}|AKIA[0-9A-Z]{16}",
    "private key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
}
EMAIL = rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[a-z]{2,}"
MAX_FILE = 8 * 1024 * 1024
MAX_TOTAL = 20 * 1024 * 1024


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def main(base, head):
    errors, needs_human, notes = [], [], []
    raw = git("diff", "--name-status", "--no-renames", "-z", f"{base}...{head}").split(b"\0")
    changes = [(raw[i].decode(), raw[i + 1].decode("utf-8", "replace")) for i in range(0, len(raw) - 1, 2)]
    matches = [GAME_PATH.fullmatch(path) for _, path in changes]
    games = sorted({m.group(1) for m in matches if m})
    outside = [path for (_, path), m in zip(changes, matches) if not m]

    if not games:
        needs_human.append("does not touch a game (tools, rules or docs)")
    else:
        if len(games) > 1:
            errors.append("one game per pull request: " + ", ".join(games))
        if outside:
            errors.append("a game pull request only changes its own folder: " + ", ".join(outside[:5]))
        if any(status != "A" for status, _ in changes):
            notes.append("changes or removes existing files")
        if git("ls-tree", base, "--", *[f"games/{name}" for name in games]):
            notes.append("updates a game that already exists")

    total = 0
    for status, path in changes:
        if status == "D":
            continue
        entry = git("--literal-pathspecs", "ls-tree", "-l", head, "--", path).split()
        if not entry or entry[0] not in (b"100644", b"100755"):
            errors.append(f"{path}: links and submodules are not allowed")
            continue
        size = int(entry[3])
        total += size
        if size > MAX_FILE:
            errors.append(f"{path}: larger than 8 MB")
            continue
        parts = path.lower().split("/")
        if "plugins" in parts or "engine" in parts:
            notes.append(f"{path}: custom engine or plugin code")
        if not games:
            continue
        data = git("cat-file", "blob", entry[2].decode())
        for label, pattern in LEAKS.items():
            if re.search(pattern, data):
                errors.append(f"{path}: {label}")
        if not parts[-1].startswith(("license", "third_party")):
            if any(not e.endswith(b"noreply.github.com") for e in re.findall(EMAIL, data)):
                errors.append(f"{path}: email address")
    if total > MAX_TOTAL:
        errors.append("pull request larger than 20 MB")

    needs_human = sorted(set(needs_human))
    notes = sorted(set(notes))
    print(json.dumps({
        "games": games,
        "errors": errors,
        "needs_human": needs_human,
        "notes": notes,
        "auto_merge_eligible": not errors and not needs_human,
    }, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
