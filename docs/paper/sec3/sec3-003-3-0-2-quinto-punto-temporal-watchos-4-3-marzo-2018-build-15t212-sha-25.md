### 3.0.2 Quinto punto temporal: watchOS 4.3 (marzo 2018, build 15T212, SHA-256 `6ba82616f90bb3a972c2d249e32a0312ed0ffb485d3333a4a46e983ae1dab627`)

**Tampoco existen `CoreTrust`, `AppleImage4` ni `__BOOTDATA` en watchOS 4.3.** XNU `4570.54.2.0.0`, 164 kexts catalogados. Ventana acotada a **marzo-2018 → sept-2018** (6 meses).

**Cierre de esta línea de bisección:** se intentó acotar más con watchOS 4.3.1 (mayo 2018) y 4.3.2 (julio 2018), las dos versiones intermedias restantes de la rama 4.x, pero **ambas devuelven HTTP 403 en el CDN de Apple** (`updates.cdn-apple.com`) — ya no están disponibles públicamente. Las versiones que sí siguen vivas (3.2.3, 4.0, 4.3) están todas alojadas en el host más antiguo `secure-appldnld.apple.com`; las que murieron (4.3.1, 4.3.2) estaban en el host más nuevo `updates.cdn-apple.com`, sugiriendo una política de retención distinta entre ambos CDNs de Apple.

**Resultado final de esta investigación de bisección — ventana de introducción confirmada: marzo-2018 → septiembre-2018**, para los tres hallazgos simultáneamente (`CoreTrust`, `AppleImage4`, `__BOOTDATA`). No se puede acotar más con fuentes públicas disponibles en este momento.

**Tabla resumen de los 5 puntos temporales analizados:**

| Build | Fecha | XNU | Kexts | CoreTrust | AppleImage4 | `__BOOTDATA` |
|---|---|---|---|---|---|---|
| 14V753 (3.2.3) | jul-2017 | 3789.70.16.0.0 | 165* | ✗ | ✗ | ✗ |
| 15R372 (4.0) | sept-2017 | 4570.4.7.0.0 | 162 | ✗ | ✗ | ✗ |
| 15T212 (4.3) | mar-2018 | 4570.54.2.0.0 | 164 | ✗ | ✗ | ✗ |
| 16R364 (5.0) | sept-2018 | 4903.204.3.0.0 | 158 | ✓ | ✓ | ✓ |
| 17U208 (6.3) | dic-2020 | 6153.144.28.0.0 | 162 | ✓ | ✓ | ✓ |

*Cifra de 3.2.3 retirada como dato de confianza en §3 (línea ~95): el catálogo original de ese build ya no está disponible para reverificar, y la aritmética de la estimación temprana de la que salió (165/163/147/17) no cuadraba. Se deja aquí solo por completitud de la tabla cronológica, no como cifra autoritativa — la cifra autoritativa del documento es la de 6.3 (162, verificada contra `tool/kext_catalog_63.tsv`).
