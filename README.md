# watchOS Kernel Wiki — Apple Watch Series 2 (`Watch2,3`)

Ingeniería inversa del kernel (XNU) y los 162 kexts de **watchOS 6.3** en un **Apple Watch Series 2 de 38mm (`Watch2,3`)**, propiedad del investigador. Investigación de seguridad autorizada, sin jailbreak — análisis estático sobre firmware público de Apple.

Esta wiki se genera con [MkDocs](https://www.mkdocs.org/) + [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/), a partir del whitepaper técnico (`PAPER_DRAFT.md`) y la narrativa en primera persona (`blog/watchos-hardening.md`) de la investigación original.

## Desarrollo local

```bash
pip install -r requirements.txt
mkdocs serve   # http://127.0.0.1:8000
```

## Estructura

- `docs/index.md` — portada y alcance exacto (versión/modelo cubiertos).
- `docs/architecture.md` — mapa de arquitectura con diagramas Mermaid de las cadenas de componentes.
- `docs/paper/` — whitepaper técnico, dividido por sección; `docs/paper/sec3/` y `docs/paper/sec83/` contienen las ~86 páginas por kext/componente.
- `docs/blog/` — narrativa en primera persona de la misma investigación.
- `docs/assets/img/` — capturas reales de Ghidra citadas en ambos documentos.

## Ética

Ningún hallazgo se presenta como vulnerabilidad confirmada salvo que se indique explícitamente. Ver [§0 — Ética de investigación](docs/paper/03-0-etica-de-investigacion-responsible-research.md).
