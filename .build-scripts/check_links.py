#!/usr/bin/env python3
import re
from pathlib import Path

DOCS = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki/docs")

link_re = re.compile(r'\]\((/[^)\s]+\.md)\)|click \w+ "(/[^"]+\.md)"')
broken = []
total = 0
for md in DOCS.rglob("*.md"):
    text = md.read_text(encoding="utf-8")
    for m in link_re.finditer(text):
        target = m.group(1) or m.group(2)
        total += 1
        target_path = DOCS / target.lstrip("/")
        if not target_path.exists():
            broken.append((str(md.relative_to(DOCS)), target))

print(f"Checked {total} internal .md links")
if broken:
    print(f"BROKEN: {len(broken)}")
    for src, tgt in broken[:50]:
        print(f"  {src} -> {tgt}")
else:
    print("All internal links resolve.")
