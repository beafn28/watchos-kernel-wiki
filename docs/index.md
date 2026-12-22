# watchOS Kernel Wiki: Apple Watch Series 2 (`Watch2,3`)

Esta wiki nace de una carencia concreta: apenas existe documentación técnica pública sobre el kernel de watchOS, a diferencia de iOS y macOS. Es una desproporción curiosa: el Apple Watch es, con diferencia, el smartwatch más comprado y más usado del mercado (en torno al 23% de la cuota global de smartwatches según Counterpoint Research), y aun así recibe muy poca atención de investigadores de seguridad en comparación con el resto del ecosistema Apple. Empecé mirando el único Apple Watch que tenía a mano, el mío, por curiosidad, sin un objetivo fijado de antemano, y de ahí salió esta investigación.

Para cubrir ese vacío con algo verificable, el trabajo se centró, de momento, en un único dispositivo y una única [build](paper/02-glosario-rapido.md): ingeniería inversa del kernel (XNU) y sus kexts en **watchOS 6.3**, sobre un **Apple Watch Series 2 de 38mm, modelo `Watch2,3`** (chip `S1P`/`T8002`, ARMv7k) propiedad de la investigadora. Investigación de seguridad autorizada, sin jailbreak y sin dispositivo comprometido: todo el análisis es, por ahora, estático, sobre el kernelcache y los kexts extraídos del firmware público de Apple. La idea es ir ampliando esto con el tiempo a más modelos y más builds, no quedarse en este único punto de partida.

!!! warning "Alcance exacto: léelo antes de citar nada de aquí"
    Todo lo documentado en esta wiki corresponde a **watchOS 6.3 (build 17U208) en el modelo `Watch2,3`**, salvo que una página diga explícitamente otra build. El catálogo de kexts **no es el mismo** en builds anteriores (158 en watchOS 5.0, menos en 3.2.3/4.0, ver [§3.2](paper/sec3/sec3-005-3-2-poda-de-superficie-de-ataque-drivers-eliminados.md)) y **nada de esto se ha verificado en otro modelo** de Apple Watch (Series 1, 3, 4...). Tratar esto como válido para "el Apple Watch" en general, sin matizar versión y modelo, sería inexacto.

## Cómo se construyó esto

Dentro de ese alcance, el análisis es estático de principio a fin: se trabaja directamente sobre el kernelcache y los kexts extraídos de firmware público de Apple, descargado con `ipsw` y examinado con `otool`, `capstone` y Ghidra, en modo headless primero y con interfaz gráfica después para los binarios que lo justificaban.

Para que ese análisis no fuera una fotografía estática, el corpus cubre siete builds de watchOS, desde 3.2.3 (2017) hasta 6.3 (2020): eso permite fechar con precisión cuándo se introdujo cada componente de seguridad, cuándo se retiró cada driver heredado, y correlacionar esos cambios con las propias notas de versión públicas de Apple.

Dentro de esas siete builds, el núcleo del trabajo son `CoreTrust` y `AppleImage4`, los dos kexts que validan la firma de todo lo que el kernel ejecuta: las 235 funciones de ambos (54 y 181 respectivamente) están decompiladas en su totalidad, no solo las que parecían relevantes a primera vista. A partir de ahí el análisis se extiende al resto del catálogo de watchOS 6.3: los 162 kexts quedan identificados y catalogados (clases `OSMetaClass` reales y superficie IPC expuesta vía `IOUserClient`), pero no todos con el mismo nivel de profundidad. Un subconjunto adicional, documentado explícitamente sección por sección, recibió decompilación función por función igual que los dos núcleos de seguridad; el resto se verificó por presencia de símbolos y strings de depuración, suficiente para descartar o priorizar, pero sin leer su lógica interna. Cada sección del documento declara en qué nivel de los tres se encuentra el componente que trata, para que la profundidad real del análisis sea verificable y no se dé por supuesta.

Para que esa diferencia de profundidad no se confunda con certeza, el documento distingue en todo momento tres niveles: lo que está confirmado directamente por código decompilado, lo que es una interpretación razonable mientras no se demuestre lo contrario, y lo que se intentó y no llegó a resolverse. Esa distinción no es un detalle de estilo: es la única forma honesta de presentar un trabajo de este tipo, y por eso cada hallazgo relevante indica explícitamente en cuál de los tres niveles se encuentra.

## Algunas curiosidades que me encontré por el camino

Con esa metodología, estas son las tres cosas que más me llamaron la atención de todo lo que apareció:

- Una autoridad de certificación de test embebida dentro de un kext compilado en modo `RELEASE` (`AppleImage4`), sin confirmar si se acepta en producción: ver [§3.8](paper/sec3/sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md).
- El único bug de memoria real confirmado de toda la investigación, un over-read de heap de 1 byte en el parser de URL de `DiskImages`/`KDIURL`, auditando los 1276 dylibs reales de userspace se confirmó que ningún proceso del sistema lo puede disparar en este dispositivo: ver [§3.52.14](paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md).
- Cómo watchOS pasó de no tener validación de firma independiente a tenerla, en los seis meses entre dos builds de 2018: ver [§3.0.1](paper/sec3/sec3-002-3-0-1-cuarto-punto-temporal-watchos-4-0-sept-2017-build-15r372-sha-256.md) y [§3.0.2](paper/sec3/sec3-003-3-0-2-quinto-punto-temporal-watchos-4-3-marzo-2018-build-15t212-sha-25.md).

## Qué NO cubre (todavía)

Nada de lo anterior cierra el trabajo del todo. Queda fuera, por ahora:

- Firmware de coprocesadores físicos (SEP, chip WiFi Broadcom, BT/NFC): solo se analizó el *driver* del kernel que habla con ellos, no su propio código interno.
- iBoot / bootloader.
- Auditoría selector-a-selector completa de todos los `UserClient`: quedan 9 candidatos reales documentados, uno por uno, en el [mapa de arquitectura](architecture.md#4-estado-de-los-candidatos-de-seguridad-abiertos), sin cerrar porque cada uno depende de dispositivo físico o de símbolos de kernel-proper no disponibles en este corpus.

## Ética de la investigación

Precisamente porque quedan candidatos sin cerrar, ningún hallazgo de esta wiki se presenta como vulnerabilidad confirmada: el único bug de memoria real detectado, un over-read de 1 byte en `KDIURL`, se cerró tras auditar todo el userspace del dispositivo sin encontrar ningún proceso capaz de dispararlo en este Apple Watch. Todo lo que aquí se documenta es propiedad del propio investigador, sobre su propio dispositivo, y se ha hecho con un objetivo de investigación, no para facilitar ningún tipo de abuso. Si algún candidato llegara a confirmarse como explotable en producción, lo reportaría de forma responsable a Apple Security Bounty antes de publicar nada al respecto: nunca como exploit funcional. Si alguien, a partir de lo documentado aquí, llega a confirmar una vulnerabilidad real y explotable, la responsabilidad de qué hacer con ese hallazgo y cómo lo gestiona es de esa persona, no mía: publicar esta investigación no exime a nadie de actuar de forma responsable con lo que encuentre. Ver el detalle completo en [§0](paper/03-0-etica-de-investigacion-responsible-research.md).

## Por dónde empezar

- **[Mapa de arquitectura](architecture.md)**: cómo encajan entre sí los componentes del kernel: cadena de confianza de arranque, cifrado de almacenamiento, el patrón de coprocesador físico, y el estado de los candidatos de seguridad abiertos.
- **[Grafo de conceptos](graph.md)**: vista de grafo de cómo se citan entre sí las páginas de la investigación.
- **[Investigación](paper/01-resumen-ejecutivo.md)**: un único recorrido que intercala el relato en primera persona del proceso real, errores propios incluidos, con el documento de referencia técnico: cobertura de los **162/162 kexts del catálogo** a nivel de clases `OSMetaClass` y superficie IPC, con el estado honesto de cada candidato de seguridad (confirmado seguro / candidato real sin explotar / sin resolver).
