#!/usr/bin/env python3
"""Convert every root-absolute link/asset reference and mermaid 'click'
href (leading '/') under docs/ into a path relative to the file that
contains it. Absolute paths break once the site is served under a
subpath (e.g. GitHub Pages' /<repo>/), because mkdocs leaves them
untouched ("left as is") instead of adjusting them for directory URLs.
Relative links, by contrast, get adjusted correctly by mkdocs itself.
"""
import os
import re
from pathlib import Path

DOCS = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki/docs")

# Matches: ](/xxx.md) / ](/xxx.png)  and  click NAME "/xxx.md"
link_re = re.compile(r'(\]\()(/[^)\s]+)(\))|(click\s+\w+\s+")(/[^"]+)(")')


def fix_file(md_path: Path) -> int:
    text = md_path.read_text(encoding="utf-8")
    src_dir = md_path.parent
    count = 0

    def repl(m):
        nonlocal count
        if m.group(2):  # markdown link/image form
            prefix, target, suffix = m.group(1), m.group(2), m.group(3)
        else:  # mermaid click form
            prefix, target, suffix = m.group(4), m.group(5), m.group(6)
        abs_target = DOCS / target.lstrip("/")
        rel = os.path.relpath(abs_target, start=src_dir)
        count += 1
        return f"{prefix}{rel}{suffix}"

    new_text = link_re.sub(repl, text)
    if new_text != text:
        md_path.write_text(new_text, encoding="utf-8")
    return count


def main():
    total = 0
    files_changed = 0
    for md in DOCS.rglob("*.md"):
        n = fix_file(md)
        if n:
            total += n
            files_changed += 1
    print(f"Rewrote {total} absolute references across {files_changed} files")


if __name__ == "__main__":
    main()
