#!/usr/bin/env python3
"""Further split the oversized §3 and §8.3 pages by their own '### ' headers.

Keeps everything before the first ### (the topical index / intro) as its
own 'index' page for that section, then one page per ### subsection.
"""
import re
import unicodedata
from pathlib import Path

WIKI = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki")
DOCS = WIKI / "docs" / "paper"


def slugify(title: str) -> str:
    title = re.sub(r"`", "", title)
    title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    title = title.lower()
    title = re.sub(r"[^a-z0-9]+", "-", title).strip("-")
    title = re.sub(r"-{2,}", "-", title)
    return title[:70] or "sub"


def split_by_h3(src_path: Path, out_dir: Path, basename: str):
    lines = src_path.read_text(encoding="utf-8").split("\n")
    first_h2 = lines[0] if lines else ""
    sections = []
    current_title = None
    current_lines = []
    intro_lines = []
    for line in lines[1:]:  # skip the ## line itself, keep separately
        m = re.match(r"^### (.*)$", line)
        if m:
            if current_title is not None:
                sections.append((current_title, current_lines))
            else:
                intro_lines_done = True
            current_title = m.group(1).strip()
            current_lines = [line]
        else:
            if current_title is None:
                intro_lines.append(line)
            else:
                current_lines.append(line)
    if current_title is not None:
        sections.append((current_title, current_lines))

    out_dir.mkdir(parents=True, exist_ok=True)
    nav = []
    idx_name = f"{basename}-00-index.md"
    (out_dir / idx_name).write_text(first_h2 + "\n" + "\n".join(intro_lines), encoding="utf-8")
    nav.append(("Índice / resumen", f"{out_dir.name}/{idx_name}"))
    for i, (title, body) in enumerate(sections, start=1):
        slug = slugify(title)
        fname = f"{basename}-{i:03d}-{slug}.md"
        (out_dir / fname).write_text("\n".join(body), encoding="utf-8")
        nav.append((title, f"{out_dir.name}/{fname}"))
    return nav


def main():
    sec3_path = DOCS / "06-3-hallazgo-central-evolucion-de-componentes-de-seguridad-del-kernel-2017-2020.md"
    sec83_path = DOCS / "16-8-3-trabajo-pendiente-de-la-fase-de-catalogo-3-18-en-adelante-consolidado-para-n.md"

    nav3 = split_by_h3(sec3_path, DOCS / "sec3", "sec3")
    nav83 = split_by_h3(sec83_path, DOCS / "sec83", "sec83")

    sec3_path.unlink()
    sec83_path.unlink()

    print(f"§3 split into {len(nav3)} pages")
    print(f"§8.3 split into {len(nav83)} pages")

    import json
    (WIKI / "nav_sec3.json").write_text(json.dumps(nav3, ensure_ascii=False, indent=2))
    (WIKI / "nav_sec83.json").write_text(json.dumps(nav83, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
