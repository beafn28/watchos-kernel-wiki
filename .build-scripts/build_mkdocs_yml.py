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

paper_by_path = {p: {t: p} for t, p in nav_paper}
sec3_entries = [{t: p} for t, p in nav_sec3]
sec83_entries = [{t: p} for t, p in nav_sec83]
blog_by_path = {p: {t: p} for t, p in nav_blog}

def P(suffix):
    for p, entry in paper_by_path.items():
        if p.endswith(suffix):
            return entry
    raise KeyError(suffix)

def B(suffix):
    for p, entry in blog_by_path.items():
        if p.endswith(suffix):
            return entry
    raise KeyError(suffix)

# Single unified nav, but grouped into named subsections instead of one
# flat list of 30+ items: whitepaper reference sections and blog narrative
# chapters stay interleaved by topic within each group. No file content
# changes — purely a nav/presentation reorganization.
investigacion_nav = [
    {"Introducción": "paper-intro.md"},
    {"Punto de partida": [
        P("01-resumen-ejecutivo.md"),
        P("02-glosario-rapido.md"),
        P("03-0-etica-de-investigacion-responsible-research.md"),
        B("01-el-dispositivo-y-por-que-watchos-en-concreto.md"),
        P("04-1-metodologia.md"),
        B("02-siete-builds-un-error-de-suposicion-incluido.md"),
    ]},
    {"Cadena de arranque y entornos alternativos": [
        P("05-2-hallazgos-cadena-de-arranque.md"),
        B("03-la-ventana-de-seis-meses.md"),
        B("04-entornos-de-arranque-que-no-existian-en-2017.md"),
        P("07-4-hallazgo-nuevo-arquitectura-de-entornos-de-arranque-alternativos-anadida-entre.md"),
    ]},
    {"El núcleo: CoreTrust, AppleImage4, AMFI": [
        B("05-coretrust-parsing-cms-escrito-a-mano-sin-apoyarse-en-boilerplate.md"),
        B("06-appleimage4-la-clase-iokit-que-si-es-y-lo-que-hay-dentro.md"),
        B("07-amfi-y-sandbox-de-strings-sueltos-a-codigo-real.md"),
        B("08-el-barrido-final-confirmar-lo-que-ya-creia-saber-no-solo-repetirlo.md"),
    ]},
    {"3. Hallazgo central (índice de kexts, 59 subsecciones)": sec3_entries},
    {"El resto del catálogo, kext a kext": [
        B("09-lo-que-hay-fuera-de-los-cuatro-kexts-principales-bluetooth-sensores-y-por-fin-co.md"),
        B("10-cosas-que-me-han-parecido-interesantes-sin-mas-pretension.md"),
        B("11-capturas-reales.md"),
        B("12-segunda-tanda-de-capturas-el-catalogo-ampliado-lwvm-healthdaemon-y-el-nucleo-del.md"),
        B("13-ampliando-el-radio-el-resto-del-catalogo-y-el-hallazgo-que-no-esperaba.md"),
        B("14-cerrando-el-catalogo-cuarenta-candidatos-mas-y-el-primer-bug-de-memoria-real-de-.md"),
        B("15-cerrando-los-hilos-que-quedaron-sueltos.md"),
        B("16-el-162-de-162-de-verdad-la-auditoria-que-encontro-el-hueco-real.md"),
    ]},
    {"Infraestructura y espacio de usuario": [
        P("08-5-hallazgos-de-infraestructura-anti-downgrade.md"),
        P("09-6-catalogo-de-daemons-de-espacio-de-usuario-string-level-limitacion-reconocida-e.md"),
        P("10-6-1-catalogo-de-entitlements-privados-relacionados-con-salud-sensores-bluetooth-.md"),
        P("11-6-2-los-kexts-de-hardware-detras-de-esos-entitlements-por-primera-vez-con-eviden.md"),
        P("12-7-curiosidades-de-cultura-interna-sin-impacto-de-seguridad-valor-narrativo.md"),
    ]},
    {"Trabajo pendiente y el CVE": [
        P("13-8-trabajo-pendiente-real-no-resuelto-en-este-analisis.md"),
        P("14-8-1-pista-de-investigacion-novedosa-cve-2020-27951-sin-writeup-publico.md"),
        P("15-8-2-resultado-del-diff-6-2-9-vs-6-3-localizacion-negativa-pero-informativa.md"),
        B("17-ocho-meses-detras-de-una-cve-sin-nombre-publico.md"),
    ]},
    {"8.3 Trabajo pendiente de la fase de catálogo (27 subsecciones)": sec83_entries},
    {"Cierre": [
        B("18-el-hilo-que-trato-con-mas-cuidado-que-ningun-otro-ecg.md"),
        P("17-9-referencias-verificadas-related-work.md"),
        B("19-balance-final.md"),
    ]},
]

nav = [
    {"Inicio": "index.md"},
    {"Mapa de arquitectura": "architecture.md"},
    {"Grafo de conceptos": "graph.md"},
    {"Investigación": investigacion_nav},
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
