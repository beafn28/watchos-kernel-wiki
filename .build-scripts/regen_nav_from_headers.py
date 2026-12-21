#!/usr/bin/env python3
"""Regenerate nav_*.json by re-reading the CURRENT '## '/'### ' header
line of each already-split page, instead of trusting the stale titles
captured at split time. Must run after any header-rewriting pass."""
import json
from pathlib import Path

WIKI = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki")
DOCS = WIKI / "docs"
SCRIPTS = WIKI / ".build-scripts"


def header_of(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("## ") or line.startswith("### "):
            return line.split(" ", 1)[1].strip()
    return path.stem


def regen(nav_path: Path):
    entries = json.loads(nav_path.read_text())
    new_entries = []
    for _old_title, rel in entries:
        full = DOCS / rel
        if not full.exists():
            print(f"MISSING: {rel}")
            new_entries.append([_old_title, rel])
            continue
        new_entries.append([header_of(full), rel])
    nav_path.write_text(json.dumps(new_entries, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{nav_path.name}: {len(new_entries)} entries refreshed")


def main():
    for name in ["nav_paper.json", "nav_sec3.json", "nav_sec83.json", "nav_blog.json"]:
        regen(SCRIPTS / name)


if __name__ == "__main__":
    main()
