# watchOS Kernel Wiki: Apple Watch Series 2 (`Watch2,3`)

Esta wiki nace de una carencia concreta: apenas existe documentación técnica pública sobre el kernel de watchOS, a diferencia de iOS y macOS. Es una desproporción curiosa: el Apple Watch es, con diferencia, el smartwatch más comprado y más usado del mercado (en torno al 23% de la cuota global de smartwatches según Counterpoint Research), y aun así recibe muy poca atención de investigadores de seguridad en comparación con el resto del ecosistema Apple. Empecé mirando el único Apple Watch que tenía a mano, el mío, por curiosidad, sin un objetivo fijado de antemano, y de ahí salió esta investigación.

Ingeniería inversa del kernel (XNU) y sus kexts en **watchOS 6.3**, sobre un **Apple Watch Series 2 de 38mm, modelo `Watch2,3`** (chip `S1P`/`T8002`, ARMv7k) propiedad del investigador. Investigación de seguridad autorizada, sin jailbreak y sin dispositivo comprometido: todo el análisis es estático, sobre el kernelcache y los kexts extraídos del firmware público de Apple.

!!! warning "Alcance exacto: léelo antes de citar nada de aquí"
    Todo lo documentado en esta wiki corresponde a **watchOS 6.3 (build 17U208) en el modelo `Watch2,3`**, salvo que una página diga explícitamente otra build. El catálogo de kexts **no es el mismo** en builds anteriores (158 en watchOS 5.0, menos en 3.2.3/4.0, ver [§3.2](paper/sec3/sec3-005-3-2-poda-de-superficie-de-ataque-drivers-eliminados.md)) y **nada de esto se ha verificado en otro modelo** de Apple Watch (Series 1, 3, 4...). Tratar esto como válido para "el Apple Watch" en general, sin matizar versión y modelo, sería inexacto.

## Qué hay aquí

- **[Mapa de arquitectura](architecture.md)**: cómo encajan entre sí los componentes del kernel: cadena de confianza de arranque, cifrado de almacenamiento, el patrón de coprocesador físico, y el estado de los candidatos de seguridad abiertos.
- **[Grafo de conceptos](graph.md)**: vista de grafo de cómo se citan entre sí las páginas de la investigación.
- **[Investigación](paper-intro.md)**: un único recorrido que intercala el relato en primera persona del proceso real, errores propios incluidos, con el documento de referencia técnico: cobertura de los **162/162 kexts del catálogo** a nivel de clases `OSMetaClass` y superficie IPC, con el estado honesto de cada candidato de seguridad (confirmado seguro / candidato real sin explotar / sin resolver).

## Algunas curiosidades que me encontré por el camino

- Una autoridad de certificación de test embebida dentro de un kext compilado en modo `RELEASE` (`AppleImage4`), sin confirmar si se acepta en producción: ver [§3.8](paper/sec3/sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md).
- El único bug de memoria real confirmado de toda la investigación, un over-read de heap de 1 byte en el parser de URL de `DiskImages`/`KDIURL`, auditando los 1276 dylibs reales de userspace se confirmó que ningún proceso del sistema lo puede disparar en este dispositivo: ver [§3.52.14](paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md).
- Cómo watchOS pasó de no tener validación de firma independiente a tenerla, en los seis meses entre dos builds de 2018: ver [§3.0.1](paper/sec3/sec3-002-3-0-1-cuarto-punto-temporal-watchos-4-0-sept-2017-build-15r372-sha-256.md) y [§3.0.2](paper/sec3/sec3-003-3-0-2-quinto-punto-temporal-watchos-4-3-marzo-2018-build-15t212-sha-25.md).

## Qué NO cubre (todavía)

- Firmware de coprocesadores físicos (SEP, chip WiFi Broadcom, BT/NFC): solo se analizó el *driver* del kernel que habla con ellos, no su propio código interno.
- iBoot / bootloader.
- Auditoría selector-a-selector completa de todos los `UserClient`: quedan ~9 candidatos reales documentados pero sin cerrar, todos dependientes de dispositivo físico o de símbolos de kernel-proper no disponibles en este corpus.

## Ética de la investigación

Ningún hallazgo de esta wiki se presenta como vulnerabilidad confirmada: el único bug de memoria real detectado, un over-read de 1 byte en `KDIURL`, se cerró tras auditar todo el userspace del dispositivo sin encontrar ningún proceso capaz de dispararlo en este Apple Watch. Todo lo que aquí se documenta es propiedad del propio investigador, sobre su propio dispositivo. Si algún candidato llegara a confirmarse como explotable en producción, lo reportaría de forma responsable a Apple Security Bounty antes de publicar nada al respecto: nunca como exploit funcional. Ver el detalle completo en [§0](paper/03-0-etica-de-investigacion-responsible-research.md).
