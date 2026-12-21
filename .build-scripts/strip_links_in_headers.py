#!/usr/bin/env python3
"""Headers (## / ###) are shown raw (not markdown-rendered) in the nav
sidebar and <title> tag. Any '[§X.Y](path)' inside a header line must
become plain '§X.Y' there -- the link stays fine in body text."""
import re
from pathlib import Path

DOCS = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki/docs")
header_re = re.compile(r"^(#{2,3} .*)$", re.MULTILINE)
link_re = re.compile(r"\[(§[\d.]+)\]\([^)]+\)")


def fix(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    count = 0

    def fix_header(m):
        nonlocal count
        line = m.group(1)
        new_line, n = link_re.subn(r"\1", line)
        count += n
        return new_line

    new_text = header_re.sub(fix_header, text)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
    return count


def main():
    total = 0
    for md in DOCS.rglob("*.md"):
        total += fix(md)
    print(f"Stripped {total} markdown links out of header lines")


if __name__ == "__main__":
    main()
