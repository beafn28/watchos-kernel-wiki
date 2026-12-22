## 3. Hallazgo central: evolución de componentes de seguridad del kernel (2017 → 2020)

*Ver también: [Mapa de arquitectura](../../architecture.md), con los diagramas de cómo encajan entre sí la cadena de confianza de arranque, la cadena de cifrado de almacenamiento, el patrón de coprocesador físico, y el estado de los candidatos de seguridad abiertos que se decompilan en esta sección.*

Catálogo completo: **162 kexts en 6.3** (cifra autoritativa, confirmada contra `tool/kext_catalog_63.tsv`: 162 líneas, 162 `CFBundleIdentifier` únicos, sin duplicados; es la misma fuente usada como base de todo el barrido de [§3.45](sec3-049-3-45-triage-final-exhaustivo-del-catalogo-completo-10-candidatos-prior.md) en adelante, incluido el cruce automatizado de [§3.52.4](../sec83/sec83-004-3-52-4-lista-maestra-real-del-catalogo-numero-exacto-no-estimacion-110.md)).

**Corrección de una cifra anterior de esta misma sección**: una primera estimación temprana de esta misma investigación citaba "165 en 3.2.3, 163 en 6.3 (147 comunes, 17 eliminados, 16 añadidos)". Ese desglose no se recalculó contra un catálogo de 3.2.3 verificado (el archivo ya no está disponible en este proyecto) y su propia aritmética no cuadraba (165 ≠ 147+17). El recuento de drivers eliminados sí está verificado por nombre en [§3.2](sec3-005-3-2-poda-de-superficie-de-ataque-drivers-eliminados.md) (15 kexts listados explícitamente, de banda base/celular y USB de chip antiguo), no 17. Se deja esa lista nombrada como la cifra de confianza para "eliminados", y se retira la cifra global de 3.2.3 por no poder reverificarla.

### Índice temático de §3

Numerada en el orden en que se escribió, no en orden temático ni siempre ascendente: la numeración se conserva tal cual para no romper referencias cruzadas ya hechas en el blog. Este índice agrupa por tema y añade el estado de cada hallazgo.

> §3.50 no existe como cabecera propia: su contenido vive dentro de [§3.49.1](sec3-055-3-49-1-applefirmwareupdatekext-un-bypass-real-de-validacion-de-firmwar.md), y no se cita realmente en ningún otro punto del texto. §3.52.8 se salta en la numeración.

**Clave de estado:** `RESUELTO` cerrado, con o sin hallazgo · `SIN HALLAZGO` auditado a fondo, sin vulnerabilidad · `NEGATIVO CONFIRMADO` búsqueda exhaustiva con resultado negativo, valor propio · `PENDIENTE` pregunta abierta real, candidato sin confirmar o límite genuino · `CORREGIDO` una afirmación anterior del documento se revirtió o se corrigió explícitamente.

#### Línea temporal y metodología de versiones

- [§3.0](sec3-001-3-0-resolucion-temporal-de-tres-puntos-actualizacion-se-anadio-un-punt.md), [§3.0.1](sec3-002-3-0-1-cuarto-punto-temporal-watchos-4-0-sept-2017-build-15r372-sha-256.md), [§3.0.2](sec3-003-3-0-2-quinto-punto-temporal-watchos-4-3-marzo-2018-build-15t212-sha-25.md) `RESUELTO` — ventana de introducción de CoreTrust/AppleImage4/`__BOOTDATA` acotada a marzo–sept. 2018
- [§3.1](sec3-004-3-1-componentes-anadidos-de-seguridad-directa.md) `CORREGIDO` — cita CVE inicial errónea, corregida a CVE-2023-41991
- [§3.2](sec3-005-3-2-poda-de-superficie-de-ataque-drivers-eliminados.md) `RESUELTO` — poda de 15 drivers legado
- [§3.3](sec3-006-3-3-nota-metodologica-el-numero-de-version-de-un-kext-no-es-fiable.md) `RESUELTO` — hallazgo metodológico: versión de kext no fiable
- [§3.4](sec3-007-3-4-contenido-del-segmento-bootdata-verificado-no-solo-su-existencia.md) `RESUELTO` — `__BOOTDATA` es zero-fill por diseño

#### Núcleo: `CoreTrust` (parser CMS/X.509), reversing original

- [§3.5](sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md) `RESUELTO, hallazgo fuerte` — desensamblado Thumb-2, 26 stubs resueltos, 2 OIDs de Apple sin documentar, 3 claves RSA ancladas, patrón trap-on-overflow
- [§3.11](sec3-016-3-11-decompilacion-exhaustiva-de-las-181-appleimage4-54-coretrust-func.md) (parte CoreTrust) `CORREGIDO` — `FUN_80614054` parsea un `CertificateSet` en bucle, no un único certificado
- [§3.12](sec3-018-3-12-segunda-tanda-resolucion-del-oid-pendiente-los-14-llamadores-de-l.md) (parte CoreTrust) `RESUELTO` — 6 OIDs de firma RSA+ECDSA, dispatcher de algoritmo confirmado
- [§3.13](sec3-019-3-13-barrido-final-de-completitud-coretrust-54-54-funciones-revisadas-.md) (parte CoreTrust) `RESUELTO` — 54/54 funciones revisadas: bucle de `SignerInfo`, BER con longitud indefinida, orquestador CMS, 9 `trap`

#### Núcleo: `AppleImage4` (parser IMG4), reversing original

- [§3.6](sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md) `RESUELTO, hallazgo fuerte` — fecha de build real, esquema de manifiesto IMG4 en claro, `AppleImage4UserClient` confirmado como clase IOKit real, arista de grafo de llamadas a `AppleMobileApNonce`
- [§3.7](sec3-010-3-7-reconstruccion-del-flujo-de-control-real-la-ruta-exacta-que-lee-el.md) `RESUELTO` — flujo de control exacto de lectura del ApNonce
- [§3.7.1](sec3-012-3-7-1-actualizacion-importante-ghidra-confirma-todo-el-analisis-manual.md) `RESUELTO` — Ghidra confirma [§3.7](sec3-010-3-7-reconstruccion-del-flujo-de-control-real-la-ruta-exacta-que-lee-el.md) al 100%
- [§3.7.2](sec3-013-3-7-2-intento-de-localizar-la-vtable-real-del-despacho-0x88-resultado-.md) `CORREGIDO, dos veces, documentado con transparencia` — vtable del despacho `+0x88`/`+0x348`: una "corrección" posterior resultó ella misma errónea por comparar contra el kernelcache de un build equivocado, revertida. El valor original, `__ZTV12IOUserClient`, era correcto. La vtable `+0x88` sí se cerró: cast confirmado a `OSData::metaClass`
- [§3.8](sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md) `PENDIENTE, Prioridad #1 del documento` — CA de test `img4 test secp256r1...` embebida en kext `RELEASE`, sigue sin confirmar si es aceptada en producción
- [§3.11](sec3-016-3-11-decompilacion-exhaustiva-de-las-181-appleimage4-54-coretrust-func.md) (parte AppleImage4) `RESUELTO`
- [§3.12](sec3-018-3-12-segunda-tanda-resolucion-del-oid-pendiente-los-14-llamadores-de-l.md) (parte AppleImage4) `RESUELTO/REFUTADO parcial` — 14 accesores de propiedad, hipótesis "SignerInfo" refutada
- [§3.13](sec3-019-3-13-barrido-final-de-completitud-coretrust-54-54-funciones-revisadas-.md) (parte AppleImage4) `RESUELTO` — tabla `IOExternalMethodDispatch` confirmada, 2 selectores válidos
- [§3.17](sec3-022-3-17-las-funciones-que-faltaban-el-resto-de-la-cadena-alrededor-del-co.md) `RESUELTO parcial`
- [§3.14](sec3-017-3-14-confirmacion-dinamica-real-emulacion-con-unicorn-engine.md) `RESUELTO` — confirmación dinámica real con `unicorn-engine`

#### AMFI y sandbox

- [§3.9](sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md) `RESUELTO`
- [§3.15](sec3-020-3-15-primer-reversing-de-codigo-real-de-amfi-y-sandbox-hasta-ahora-sol.md) `RESUELTO` — AMFI valida tamaño/estructura antes de parsear, motor de bytecode SBPL localizado
- [§3.16](sec3-021-3-16-barrido-final-individual-sobre-amfi-sandbox-y-las-funciones-media.md) `RESUELTO` — `AMFIUnserializeXML`: parser de plist iterativo, defensa real contra desbordamiento de pila; 69 opcodes de SBPL cubiertos, sin nombre semántico público (`PENDIENTE` menor)

#### `corecrypto`

- [§3.18](sec3-023-3-18-com-apple-kec-corecrypto-analizado-directamente-por-primera-vez-n.md) `RESUELTO, hallazgo no buscado` — catálogo FIPS 140-2, reparto de secretos tipo Shamir no documentado antes, cero `trap` en todo el binario

#### Clasificación formal de hallazgos (tabla de referencia)

- [§3.10](sec3-015-3-10-clasificacion-formal-de-los-hallazgos-del-nucleo-original-4-kexts.md) — tabla H-01 a H-11, con su propio estado de confianza por fila

#### El patrón de coprocesador físico (Bluetooth/NFC/háptica) y la Digital Crown

Contraejemplo real, corregido tras 6 intentos.

- [§6.2](../11-6-2-los-kexts-de-hardware-detras-de-esos-entitlements-por-primera-vez-con-eviden.md) `RESUELTO` — `AppleBluetooth`: shim trivial
- [§3.20](sec3-024-3-20-busqueda-de-kexts-de-movimiento-inerciales-negativo-confirmado-y-.md) `NEGATIVO CONFIRMADO`
- [§3.30](sec3-034-3-30-nfc-apple-pay-el-chip-stockholm-y-el-mismo-patron-de-shim-ya-conf.md) `RESUELTO` — `AppleStockholmControl`/NFC
- [§3.31](sec3-035-3-31-taptic-engine-negativo-confirmado-y-el-patron-de-coprocesador-se-.md) `NEGATIVO CONFIRMADO` — Taptic
- [§3.33](sec3-037-3-33-triage-de-los-kexts-sin-pista-clara-por-nombre-dos-candidatos-sal.md), [§3.41](sec3-045-3-41-segundo-triage-de-12-kexts-nuevos-tres-candidatos-fuertes-para-la.md), [§3.45](sec3-049-3-45-triage-final-exhaustivo-del-catalogo-completo-10-candidatos-prior.md) `REFERENCIA` — triages
- [§3.38](sec3-042-3-38-appleosmiumhideventservice-hipotesis-de-digital-crown-sin-confirm.md), [§3.42](sec3-046-3-42-applehidtransport-la-digital-crown-sigue-sin-identificarse-cuarto.md) `NEGATIVO` — Digital Crown, intentos 2º/4º
- [§3.48](sec3-052-3-48-applem68buttons-quinto-y-ultimo-intento-de-la-digital-crown-concl.md) `NEGATIVO, luego CORREGIDO` — 5º intento, "conclusión consolidada" errónea
- [§3.48.1](sec3-053-3-48-1-correccion-importante-la-conclusion-anterior-era-incorrecta-la-.md) **`CORREGIDO`** — `AppleLisaHIDEventDriver` SÍ es la Digital Crown real, en el kernel del AP, confirmado también en userspace vía `CSLUILisaControl`; `handleReport()` auditado; validación de rango de grados sigue sin localizar (`PENDIENTE`)
- [§3.49](sec3-054-3-49-los-ultimos-4-del-top-10-el-framework-mailbox-que-confirma-el-aop.md) `RESUELTO` — `AppleA7IOP`: mailbox del AOP y del SEP vía `wakeSEPFromNap()`

#### Cifrado de almacenamiento, claves y la interfaz AP↔SEP

- [§3.21](sec3-025-3-21-iocryptoacceleratorfamily-aceleracion-criptografica-por-hardware-.md) `RESUELTO` — `IOCryptoAcceleratorFamily`: clase base abstracta
- [§3.46](sec3-050-3-46-apples8000aes-cierra-el-circulo-de-3-21-la-subclase-real-del-acel.md) `RESUELTO` — `AppleS8000AES` cierra [§3.21](sec3-025-3-21-iocryptoacceleratorfamily-aceleracion-criptografica-por-hardware-.md)
- [§3.27](sec3-031-3-27-apfs-kext-y-encryptedblockstorage-se-cierra-la-cadena-de-cifrado-.md) `RESUELTO` — `apfs`+`EncryptedBlockStorage`: cadena hasta AKS/SEP
- [§3.24](sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md) `RESUELTO` — SEP trio; USB Restricted Mode confirmado por primera vez; dispatcher real de `AppleSEPUserClient` resuelto en 4º intento, con límite remanente confirmado genuino
- [§3.26](sec3-030-3-26-applemobileapnonce-se-cierra-el-circulo-del-apnonce-origen-hash-p.md) `RESUELTO` — ApNonce
- [§3.34](sec3-038-3-34-applesse-a-fondo-no-es-apple-pay-pero-es-autenticacion-real-de-se.md) `RESUELTO` — `AppleSSE`: NO es Apple Pay, gate de producción confirmado estática y dinámicamente
- [§3.35](sec3-039-3-35-bateria-pmu-parametros-termicos-reales-y-una-curiosidad-historica.md) `SIN HALLAZGO` — Batería/PMU: parámetros térmicos reales; curiosidad histórica: AirPower sigue vivo en el binario de 2020

#### Comunicaciones (WiFi/USB/Bluetooth)

- [§3.22](sec3-026-3-22-applebcmwlancore-el-kext-mas-grande-del-catalogo-auditado-por-mue.md) `SIN HALLAZGO` — `AppleBCMWLANCore`
- [§3.25](sec3-029-3-25-io80211family-el-otro-lado-de-la-pila-wifi-parsing-real-del-4-way.md) `SIN HALLAZGO` — `IO80211Family`
- [§3.29](sec3-033-3-29-la-pila-usb-hipotesis-de-superficie-minima-refutada-no-confirmada.md) `REFUTADO` — hipótesis de USB mínimo refutada
- [§3.32](sec3-036-3-32-el-parsing-de-information-elements-802-11-en-applebcmwlancore-la-.md) `SIN HALLAZGO` — parsing IE 802.11

#### DRM, pagos y pipeline de display

- [§3.23](sec3-027-3-23-fairplay-lskd-tabla-de-dispatch-real-que-resulta-ser-pura-delegac.md) `PARCIAL` — `FairPlayIOKit`/`LSKDIOKit`
- [§3.28](sec3-032-3-28-appleauthcp-y-provinfoiokit-autenticacion-de-accesorios-mfi-y-un-.md) `CANDIDATO REAL SIN EXPLOTAR` — `AppleAuthCP`: bcopy sin clamp en `FUN_8137c9bc`, cadena completa trazada hasta el coprocesador MFi; `ProvInfoIOKit` sin hallazgo
- [§3.39](sec3-043-3-39-el-pipeline-de-display-hdcp-2-x-real-confirmado-en-un-dispositivo.md), [§3.40](sec3-044-3-40-el-pipeline-de-display-completado-strings-de-hdcp-localizadas-en-.md) `RESUELTO` — HDCP real confirmado; tabla de dispatch cerrada tras 6 intentos como "código no alcanzable en este target"
- [§3.43](sec3-047-3-43-ioavdisplaymemoryuserclient-tabla-de-dispatch-de-16-entradas-4-se.md) `RESUELTO` — `IOAVDisplayMemoryUserClient`: 16/16 handlers
- [§3.44](sec3-048-3-44-agxgx2-gpu-validacion-real-confirmada-en-la-ruta-de-comandos-con-.md) `RESUELTO` — `AGXGX2`: mecanismo y singleton resueltos con certeza, es la vtable de `IOAcceleratorFamily2`, no kernel-base sin reclamar
- [§3.51](sec3-056-3-51-lskdiokit-el-unico-binario-del-catalogo-analizado-con-ofuscacion.md) `RESUELTO` — `LSKDIOKit`: ofuscación confirmada, los 4 dispatchers desofuscados bit-exacto

#### Candidatos con bypass real confirmado por código (explotabilidad en producción sin confirmar)

- [§3.37](sec3-041-3-37-appleastrisgpioprobe-una-anomalia-estructural-real-en-la-logica-d.md) `PENDIENTE` — `AppleAstrisGpioProbe`: JTAG/SWD
- [§3.49.1](sec3-055-3-49-1-applefirmwareupdatekext-un-bypass-real-de-validacion-de-firmwar.md) `PENDIENTE` — `AppleFirmwareUpdateKext`: bypass de Image4 vía boot-arg `skipFWValidation`

#### Hallazgos en hardware físico (conector, botones)

- [§3.47](sec3-051-3-47-appletristar-el-controlador-fisico-del-conector-activo-y-no-vesti.md) `SIN HALLAZGO` — `AppleTriStar`

#### Verificación de calidad del descarte masivo del triage (6 tandas) y candidatos recuperados

Reversing profundo real, no solo strings.

- [§3.52](sec3-057-3-52-verificacion-de-calidad-del-descarte-masivo-del-triage-un-candida.md) `SIN HALLAZGO` — `UDIFDiskImage`
- [§3.52.1](sec3-058-3-52-1-segunda-ronda-de-verificacion-de-calidad-la-subestimacion-es-si.md) `RESUELTO, hallazgo metodológico` — subestimación sistemática del descarte, ~70% de recuperación
- [§3.52.1.1](../sec83/sec83-001-3-52-1-1-iosurfacerootuserclient-tabla-de-44-selectores-localizada-val.md) `RESUELTO/SIN HALLAZGO` — `IOSurfaceRootUserClient`: cobertura completa 44/44 selectores; un candidato de leak de KASLR en el selector 30 planteado y refutado con evidencia sólida
- [§3.52.2](../sec83/sec83-002-3-52-2-applejpegdriver-las-strings-de-overflow-son-logging-a-posterior.md) `RESUELTO` — `AppleJPEGDriver`: banderas DMA desde hardware real confirmadas; dispatch `executeOperation_gated` vive fuera del kext
- [§3.52.3](../sec83/sec83-003-3-52-3-appleeffaceablestorage-dispatcher-real-localizado-triple-gate-f.md) `RESUELTO` — `AppleEffaceableStorage`: triple gate fail-closed
- [§3.52.4](../sec83/sec83-004-3-52-4-lista-maestra-real-del-catalogo-numero-exacto-no-estimacion-110.md) `RESUELTO` — lista maestra real: **162/162 kexts con al menos un tipo de atención**
- [§3.52.5](../sec83/sec83-005-3-52-5-ioacceleratorfamily2-cadena-de-validacion-de-tokens-gpu-confirm.md) `SIN HALLAZGO` — `IOAcceleratorFamily2`
- [§3.52.6](../sec83/sec83-006-3-52-6-iohidfamily-4-tablas-de-dispatch-localizadas-por-codigo-un-cand.md) `RESUELTO` — `IOHIDFamily`: candidato de asignación resuelto como DoS por `panic()`, no corrupción; `SharedMemorySize` con clamp real
- [§3.52.7](../sec83/sec83-007-3-52-7-applearmplatform-registro-de-userclient-gateado-por-propiedad-d.md) `RESUELTO, con matices` — `AppleARMPlatform`: gate de `UserClient` es la propiedad estándar `"reg"`, no debug; `AppleFabricTraceUserClient` sin validación de carveout, mitigado por ausencia del nodo "fabric" en este dispositivo
- [§3.52.9](../sec83/sec83-008-3-52-9-coreanalyticsfamily-iocecfamily-ioreportfamily-reversing-real-s.md) `SIN HALLAZGO` — `CoreAnalyticsFamily`/`IOCECFamily`/`IOReportFamily`
- [§3.52.10](../sec83/sec83-009-3-52-10-lightweightvolumemanager-e-iousbdevicefamily-validacion-real-c.md) `SIN HALLAZGO/CORREGIDO` — `LightweightVolumeManager`; `IOUSBDeviceFamily` corrige hipótesis: el parser es del modo gadget propio, no de un host externo
- [§3.52.11](../sec83/sec83-010-3-52-11-ioaudiocodecs-ioaudio2family-parser-de-bitstream-validado-una-.md) `RESUELTO/SIN HALLAZGO` — `IOAudioCodecs`/`IOAudio2Family`: ventana de 8 bytes de AC-3 queda sin poblador identificado pero inofensiva en la práctica; los 3 vtable-slots del dispatcher confirmados como stubs triviales, CONFIRMADO SEGURO
- [§3.52.12](../sec83/sec83-011-3-52-12-appleppm-setbudget-escribe-un-valor-de-userland-sin-validar-si.md) `RESUELTO` — `ApplePPM::setBudget`: sin validación, pero sin vía de corrupción de memoria confirmado; `AppleDialogPMU` delega en framework genérico
- [§3.52.13](../sec83/sec83-012-3-52-13-iostreamfamily-candidato-de-buffer-compartido-confirmado-por-c.md) `RESUELTO parcial` — `IOStreamFamily`: tabla de dispatch propia (no `IOExternalMethodDispatch` estándar) y 2 de 8 selectores decompilados con validación de cola circular real; queda sin cerrar si el tamaño del argumento de usuario se valida antes de llegar al dispatcher (nota de infraestructura: bug de Ghidra `mac_x86_64` vs `arm64` documentado aquí)
- [§3.52.14](../sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md) `CERRADO, único bug de memoria real de toda la investigación` — `DiskImages`/`KDIURL`: over-read de 1 byte confirmado por código; confirmado sin alcanzabilidad desde userspace en watchOS 6.3 (auditados los 1276 dylibs reales del runtime, ninguno abre un `UserClient` hacia `DiskImages`)
- [§3.52.15](../sec83/sec83-014-3-52-15-applehdqgasgaugecontrol-primitivas-de-bus-decompiladas-candida.md) `RESUELTO` — `AppleHDQGasGaugeControl`: validación de 32 bytes confirmada
- [§3.52.16](../sec83/sec83-015-3-52-16-applemultitouchspi-appleinputdevicesupport-check-de-longitud-c.md) `RESUELTO/SIN HALLAZGO` — `AppleMultitouchSPI`/`AppleInputDeviceSupport`
- [§3.52.17](../sec83/sec83-016-3-52-17-lskdiokitmse-variante-de-capacidad-reducida-sin-la-ofuscacion-.md) `RESUELTO/SIN HALLAZGO` — `LSKDIOKitMSE`: cierra los ~20 candidatos recuperados

#### Superficie `IOExternalMethodDispatch` con handlers reales de datos

- §3.19 `RESUELTO/SIN HALLAZGO` — `AppleDieTempControllerUserClient`

#### Negativos confirmados por búsqueda exhaustiva (valor propio, no fallo de método)

- [§3.20](sec3-024-3-20-busqueda-de-kexts-de-movimiento-inerciales-negativo-confirmado-y-.md), [§3.31](sec3-035-3-31-taptic-engine-negativo-confirmado-y-el-patron-de-coprocesador-se-.md), [§3.36](sec3-040-3-36-ioskywalkfamily-el-doorbell-overflow-es-diagnostico-no-una-defens.md), y los intentos 2º/4º/5º de la Digital Crown ([§3.38](sec3-042-3-38-appleosmiumhideventservice-hipotesis-de-digital-crown-sin-confirm.md), [§3.42](sec3-046-3-42-applehidtransport-la-digital-crown-sigue-sin-identificarse-cuarto.md), [§3.48](sec3-052-3-48-applem68buttons-quinto-y-ultimo-intento-de-la-digital-crown-concl.md), corregido en [§3.48.1](sec3-053-3-48-1-correccion-importante-la-conclusion-anterior-era-incorrecta-la-.md))

#### Hallazgos de "esto no es lo que parecía"

- [§3.36](sec3-040-3-36-ioskywalkfamily-el-doorbell-overflow-es-diagnostico-no-una-defens.md) `RESUELTO/CORREGIDO` — `IOSkywalkFamily`: "doorbell overflow" es diagnóstico, no bounds-check, deshabilitado por defecto

#### Pendientes genuinos (límites de kernel-base sin símbolos o ambigüedad tras reverificación)

- [§3.24](sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md) — símbolo `0x80e732d2`, confirmado genuino
- [§3.8](sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md) — CA de test, Prioridad #1
