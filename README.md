# watchOS Kernel Wiki

Ingeniería inversa del kernel XNU y sus kexts en watchOS. Objetivo del proyecto: una wiki por modelo y build de Apple Watch, no de uno solo.

**Estado real de cobertura**: hoy solo hay un modelo/build cubierto, watchOS 6.3 en Apple Watch Series 2 (`Watch2,3`), dispositivo propio del investigador. 162/162 kexts del catálogo, decompilados función por función (clases `OSMetaClass` y superficie IPC resueltas). Otros modelos, chips y builds quedan fuera por ahora.

**Lo que falta, explícito**: todo el análisis aquí es estático, sobre el kernelcache y los kexts extraídos del firmware público. No hay verificación dinámica en el dispositivo real (ejecución, tracing, fuzzing, ni confirmación de los candidatos abiertos conectando el reloj). Eso es trabajo pendiente, no hecho todavía.

MkDocs + Material. Fuente: `PAPER_DRAFT.md` (whitepaper técnico) y `blog/watchos-hardening.md` (narrativa en primera persona de la misma investigación).

## Desarrollo local

```bash
pip install -r requirements.txt
mkdocs serve   # http://127.0.0.1:8000
```

## Estructura

- `docs/index.md`: portada y alcance exacto (versión/modelo cubiertos).
- `docs/architecture.md`: mapa de arquitectura con diagramas Mermaid de las cadenas de componentes.
- `docs/paper/`: whitepaper técnico. `docs/paper/sec3/` y `docs/paper/sec83/`: ~86 páginas por kext/componente.
- `docs/blog/`: narrativa en primera persona de la misma investigación.
- `docs/assets/img/`: capturas de Ghidra citadas en ambos documentos.

## Ética

Ningún hallazgo se presenta como vulnerabilidad confirmada salvo que se indique explícitamente. Ver [§0](docs/paper/03-0-etica-de-investigacion-responsible-research.md).
