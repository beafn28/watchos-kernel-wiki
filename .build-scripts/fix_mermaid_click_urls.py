#!/usr/bin/env python3
"""Mermaid 'click' hrefs are raw strings read by mermaid.js in the
browser -- mkdocs' own link post-processor (which correctly folds a
relative '.md' link into the final directory-URL form, e.g.
'sibling.md' -> '../sibling/') never touches them. Rewrite each one
directly into the final directory-URL form mkdocs would have produced.
"""
import os
import re
from pathlib import Path

DOCS = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki/docs")
click_re = re.compile(r'(click\s+\w+\s+")([^"]+\.md)(")')


def final_url(target_md: Path, src_dir: Path, src_is_index: bool) -> str:
    target_dir = target_md.parent
    target_stem = target_md.stem
    rel_dir = os.path.relpath(target_dir, start=src_dir)
    if target_stem == "index":
        url = (rel_dir + "/") if rel_dir != "." else "./"
    else:
        url = f"{target_stem}/" if rel_dir == "." else f"{rel_dir}/{target_stem}/"
    if not src_is_index:
        url = "../" + url
    return url


def fix_file(md_path: Path) -> int:
    text = md_path.read_text(encoding="utf-8")
    src_dir = md_path.parent
    src_is_index = md_path.stem == "index"
    count = 0

    def repl(m):
        nonlocal count
        prefix, rel_target, suffix = m.group(1), m.group(2), m.group(3)
        abs_target = (src_dir / rel_target).resolve()
        url = final_url(abs_target, src_dir, src_is_index)
        count += 1
        return f"{prefix}{url}{suffix}"

    new_text = click_re.sub(repl, text)
    if new_text != text:
        md_path.write_text(new_text, encoding="utf-8")
    return count


def main():
    total = 0
    for md in DOCS.rglob("*.md"):
        total += fix_file(md)
    print(f"Rewrote {total} mermaid click hrefs")


if __name__ == "__main__":
    main()
