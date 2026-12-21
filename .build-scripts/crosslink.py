#!/usr/bin/env python3
"""Build a §X.Y -> page-path map from the generated page titles, then
rewrite every literal '§X.Y' citation across all generated pages into a
real markdown link to that page. Never invents a target: only links
when the exact section number appears as a title of a generated page.
"""
import json
import re
from pathlib import Path

WIKI = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki")
DOCS = WIKI / "docs"

nav_sec3 = json.loads((WIKI / "nav_sec3.json").read_text())
nav_sec83 = json.loads((WIKI / "nav_sec83.json").read_text())
nav_paper = json.loads((WIKI / "nav_paper.json").read_text())

SECTION_MAP = {}  # "3.27" -> "paper/sec3/sec3-031-....md"

num_re = re.compile(r"^(\d+(?:\.\d+)+|\d+)\s")


def register(title, path):
    m = num_re.match(title)
    if m:
        num = m.group(1)
        # keep first occurrence (sec3 preferred over sec83 for the canonical page)
        SECTION_MAP.setdefault(num, path)


for t, p in nav_sec3:
    register(t, p)
for t, p in nav_paper:
    register(t, p)
for t, p in nav_sec83:
    # §8.3 subsections are titled like "3.52.5 ..." too (pending-work entries
    # mirroring §3.52.x numbers) -- register them only if not already pointing
    # at a canonical §3 page, to avoid overriding the main section with the
    # "pending work" one.
    m = num_re.match(t)
    if m and m.group(1) not in SECTION_MAP:
        register(t, p)

print(f"Resolved {len(SECTION_MAP)} section numbers to pages")

# sort numbers longest-first so "3.52.13" matches before "3.52"
numbers_sorted = sorted(SECTION_MAP.keys(), key=len, reverse=True)
pattern = re.compile(
    r"§(" + "|".join(re.escape(n) for n in numbers_sorted) + r")(?![\d.])"
)


def make_relative(from_file: Path, to_rel: str) -> str:
    to_path = DOCS / to_rel
    rel = Path("/" + to_rel)  # mkdocs supports root-relative links from docs/
    return str(rel)


def link_replacer(from_file):
    def _repl(m):
        num = m.group(1)
        target = SECTION_MAP[num]
        href = make_relative(from_file, target)
        return f"[§{num}]({href})"
    return _repl


count = 0
for md_file in DOCS.rglob("*.md"):
    text = md_file.read_text(encoding="utf-8")
    # don't touch "§" that's already inside a markdown link e.g. [§3.27](...)
    # simplest guard: temporarily protect existing "](...)" spans is overkill;
    # our pattern requires a bare "§X.Y" not preceded by "[", so check that.
    def safe_repl(m, from_file=md_file):
        start = m.start()
        if start > 0 and text[start - 1] == "[":
            return m.group(0)
        num = m.group(1)
        target = SECTION_MAP[num]
        href = make_relative(from_file, target)
        return f"[§{num}]({href})"

    new_text = pattern.sub(safe_repl, text)
    if new_text != text:
        md_file.write_text(new_text, encoding="utf-8")
        count += 1

print(f"Rewrote cross-references in {count} files")
