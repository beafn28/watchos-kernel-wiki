#!/usr/bin/env python3
"""Generate mkdocs.yml nav from the split pages, grouping §3 and §8.3
sub-pages under collapsible nav sections instead of one flat list."""
import json
import yaml
from pathlib import Path

WIKI = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki")

nav_paper = json.loads((WIKI / ".build-scripts" / "nav_paper.json").read_text())
nav_sec3 = json.loads((WIKI / ".build-scripts" / "nav_sec3.json").read_text())
nav_sec83 = json.loads((WIKI / ".build-scripts" / "nav_sec83.json").read_text())
nav_blog = json.loads((WIKI / ".build-scripts" / "nav_blog.json").read_text())

paper_nav = []
for title, path in nav_paper:
    if path.startswith("paper/06-") or "hallazgo-central" in path:
        # replaced by the sec3 group, skip (file was deleted)
        continue
    if "8-3-trabajo-pendiente-de-la-fase" in path:
        continue
    paper_nav.append({title: path})

sec3_entries = [{t: p} for t, p in nav_sec3]
sec83_entries = [{t: p} for t, p in nav_sec83]
blog_entries = [{t: p} for t, p in nav_blog]

# insert the §3 group right after "2. Hallazgos: cadena de arranque"
final_paper_nav = []
for entry in paper_nav:
    final_paper_nav.append(entry)
    title = list(entry.keys())[0]
    if title.startswith("2. Hallazgos"):
        final_paper_nav.append({"3. Hallazgo central (índice de kexts, 59 subsecciones)": sec3_entries})
    if title.startswith("8.2 Resultado del diff"):
        final_paper_nav.append({"8.3 Trabajo pendiente de la fase de catálogo (27 subsecciones)": sec83_entries})

nav = [
    {"Inicio": "index.md"},
    {"Mapa de arquitectura": "architecture.md"},
    {"Grafo de conceptos": "graph.md"},
    {"Whitepaper técnico": [{"Introducción": "paper-intro.md"}] + final_paper_nav},
    {"Narrativa (blog)": [{"Introducción": "blog-intro.md"}] + blog_entries},
]

config = {
    "site_name": "watchOS Kernel Wiki: Apple Watch Series 2 (Watch2,3)",
    "site_url": "https://beafn28.github.io/watchos-kernel-wiki/",
    "copyright": "CC BY-NC-SA 4.0",
    "site_description": "Ingeniería inversa del kernel y kexts de watchOS 6.3 en un Apple Watch Series 2 (Watch2,3). Investigación de seguridad autorizada sobre un dispositivo propio.",
    "repo_name": "watchos-kernel-wiki",
    "theme": {
        "name": "material",
        "language": "es",
        "palette": [
            {"scheme": "slate", "primary": "teal", "accent": "teal", "toggle": {"icon": "material/brightness-4", "name": "Modo claro"}},
            {"scheme": "default", "primary": "teal", "accent": "teal", "toggle": {"icon": "material/brightness-7", "name": "Modo oscuro"}},
        ],
        "features": [
            "navigation.instant",
            "navigation.tracking",
            "navigation.sections",
            "navigation.indexes",
            "navigation.top",
            "toc.follow",
            "search.suggest",
            "search.highlight",
            "content.code.copy",
        ],
    },
    "markdown_extensions": [
        "admonition",
        "attr_list",
        "md_in_html",
        "tables",
        "footnotes",
        "pymdownx.details",
        {"pymdownx.superfences": {
            "custom_fences": [
                {"name": "mermaid", "class": "mermaid", "format": "!!python/name:pymdownx.superfences.fence_code_format"}
            ]
        }},
        {"pymdownx.highlight": {"anchor_linenums": True}},
        {"toc": {"permalink": True}},
    ],
    "extra_javascript": [
        "https://unpkg.com/vis-network@9.1.9/standalone/umd/vis-network.min.js",
        "javascripts/graph.js",
    ],
    "nav": nav,
}

yaml_text = yaml.dump(config, allow_unicode=True, sort_keys=False, width=200)
# PyYAML quotes the !!python/name tag as a plain string; unquote it so
# mkdocs' loader actually resolves it to the real Python object.
yaml_text = yaml_text.replace(
    "format: '!!python/name:pymdownx.superfences.fence_code_format'",
    "format: !!python/name:pymdownx.superfences.fence_code_format",
)
(WIKI / "mkdocs.yml").write_text(yaml_text, encoding="utf-8")
print("mkdocs.yml written")
