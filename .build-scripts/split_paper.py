#!/usr/bin/env python3
"""Split PAPER_DRAFT.md and the blog into per-top-level-section wiki pages.

Does not invent new organization: splits strictly on the document's own
top-level `## ` headers, preserving every line of content and every
sub-header (`### `, etc.) inside each resulting page. Image references
(`blog/xxx.png`) are rewritten to the wiki's own `assets/` path.
"""
import re
import unicodedata
from pathlib import Path

ROOT = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research")
WIKI = ROOT / "wiki"
DOCS = WIKI / "docs"


def slugify(title: str) -> str:
    title = re.sub(r"`", "", title)
    title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    title = title.lower()
    title = re.sub(r"[^a-z0-9]+", "-", title).strip("-")
    title = re.sub(r"-{2,}", "-", title)
    return title[:80] or "section"


def split_top_level(path: Path):
    """Return list of (title, body_lines) split on lines matching '^## [^#]'."""
    lines = path.read_text(encoding="utf-8").split("\n")
    sections = []
    current_title = None
    current_lines = []
    for line in lines:
        m = re.match(r"^## ([^#].*)$", line)
        if m:
            if current_title is not None:
                sections.append((current_title, current_lines))
            current_title = m.group(1).strip()
            current_lines = [line]
        else:
            if current_title is None:
                # preamble before first ## header (title, intro)
                if current_title is None and line.strip():
                    pass
                current_lines = current_lines if current_title else current_lines
            current_lines.append(line)
    if current_title is not None:
        sections.append((current_title, current_lines))
    # preamble = everything before first "## "
    first_idx = next((i for i, l in enumerate(lines) if re.match(r"^## [^#]", l)), len(lines))
    preamble = lines[:first_idx]
    return preamble, sections


def rewrite_image_paths(text: str, image_prefix: str) -> str:
    # original refs look like: ](blog/xxxxx.png) or ](ghidra_xxx.png)
    return re.sub(r"\]\((?:blog/)?([a-z0-9_]+\.png)\)", rf"](/{image_prefix}/\1)", text)


def write_page(dirpath: Path, order: int, title: str, body_lines, image_prefix):
    dirpath.mkdir(parents=True, exist_ok=True)
    slug = slugify(title)
    fname = f"{order:02d}-{slug}.md"
    text = "\n".join(body_lines)
    text = rewrite_image_paths(text, image_prefix)
    (dirpath / fname).write_text(text, encoding="utf-8")
    return fname, title


def main():
    paper_preamble, paper_sections = split_top_level(ROOT / "PAPER_DRAFT.md")
    blog_preamble, blog_sections = split_top_level(ROOT / "blog" / "watchos-hardening.md")

    paper_dir = DOCS / "paper"
    blog_dir = DOCS / "blog"

    paper_nav = []
    for i, (title, body) in enumerate(paper_sections, start=1):
        fname, t = write_page(paper_dir, i, title, body, "assets/paper")
        paper_nav.append((t, f"paper/{fname}"))

    blog_nav = []
    for i, (title, body) in enumerate(blog_sections, start=1):
        fname, t = write_page(blog_dir, i, title, body, "assets/blog")
        blog_nav.append((t, f"blog/{fname}"))

    # preamble pages (title/exec summary before first ##)
    (DOCS / "paper-intro.md").write_text(
        rewrite_image_paths("\n".join(paper_preamble), "assets/paper"), encoding="utf-8"
    )
    (DOCS / "blog-intro.md").write_text(
        rewrite_image_paths("\n".join(blog_preamble), "assets/blog"), encoding="utf-8"
    )

    print(f"paper sections: {len(paper_sections)}")
    print(f"blog sections: {len(blog_sections)}")

    import json
    (WIKI / "nav_paper.json").write_text(json.dumps(paper_nav, ensure_ascii=False, indent=2))
    (WIKI / "nav_blog.json").write_text(json.dumps(blog_nav, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
