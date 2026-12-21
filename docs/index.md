# watchOS Kernel Wiki — Apple Watch Series 2 (`Watch2,3`)

Ingeniería inversa del kernel (XNU) y sus kexts en **watchOS 6.3**, sobre un **Apple Watch Series 2 de 38mm, modelo `Watch2,3`** (chip `S1P`/`T8002`, ARMv7k) propiedad del investigador. Investigación de seguridad autorizada, sin jailbreak y sin dispositivo comprometido: todo el análisis es estático, sobre el kernelcache y los kexts extraídos del firmware público de Apple.

!!! warning "Alcance exacto: léelo antes de citar nada de aquí"
    Todo lo documentado en esta wiki corresponde a **watchOS 6.3 (build 17U208) en el modelo `Watch2,3`**, salvo que una página diga explícitamente otra build. El catálogo de kexts **no es el mismo** en builds anteriores (158 en watchOS 5.0, menos en 3.2.3/4.0, ver [§3.2](paper/sec3/sec3-005-3-2-poda-de-superficie-de-ataque-drivers-eliminados.md)) y **nada de esto se ha verificado en otro modelo** de Apple Watch (Series 1, 3, 4...). Tratar esto como válido para "el Apple Watch" en general, sin matizar versión y modelo, sería inexacto.

## Qué hay aquí

- **[Mapa de arquitectura](architecture.md)**: cómo encajan entre sí los componentes del kernel: cadena de confianza de arranque, cifrado de almacenamiento, el patrón de coprocesador físico, y el estado de los candidatos de seguridad abiertos.
- **[Whitepaper técnico](paper-intro.md)**: el documento de referencia, estilo académico-defensivo. 102 secciones, cobertura de los **162/162 kexts del catálogo** a nivel de clases `OSMetaClass` y superficie IPC, con el estado honesto de cada candidato de seguridad (confirmado seguro / candidato real sin explotar / sin resolver).
- **[Narrativa (blog)](blog-intro.md)**: la misma investigación contada en primera persona, con el proceso real de reversing (incluidos los errores propios, los callejones sin salida, y cómo se corrigieron), más 60 capturas reales de Ghidra.

## Qué NO cubre (todavía)

- Firmware de coprocesadores físicos (SEP, chip WiFi Broadcom, BT/NFC): solo se analizó el *driver* del kernel que habla con ellos, no su propio código interno.
- iBoot / bootloader.
- Auditoría selector-a-selector completa de todos los `UserClient`: quedan ~9 candidatos reales documentados pero sin cerrar, todos dependientes de dispositivo físico o de símbolos de kernel-proper no disponibles en este corpus.

## Ética de la investigación

Ningún hallazgo de esta wiki se presenta como vulnerabilidad confirmada salvo que se diga explícitamente (hay exactamente uno: un over-read de 1 byte de bajo impacto en `KDIURL`, sin alcanzabilidad confirmada desde userspace). Todo lo que aquí se documenta es propiedad del propio investigador, sobre su propio dispositivo. Si algún candidato llegara a confirmarse como explotable en producción, lo reportaría de forma responsable a Apple Security Bounty antes de publicar nada al respecto: nunca como exploit funcional. Ver el detalle completo en [§0](paper/03-0-etica-de-investigacion-responsible-research.md).
