## Capturas de Ghidra (grupo 2): catálogo ampliado

Las cuarenta y una imágenes de este bloque corresponden a los hallazgos descritos en el resto de este texto, a partir de aquí. Igual que las anteriores, son capturas reales de pantalla sobre Ghidra con cada binario importado y analizado. Tres de ellas (LwVM, HealthDaemon/NanoHealthDaemon y el propio kernelcache para `_IOMalloc`/`_kalloc`) requirieron re-extraer el binario correspondiente directamente del kernelcache o del dyld shared cache, porque el `.bin` aislado que había usado en el análisis original ya no existía en disco.

**`IOAcceleratorFamily2`: validación real y la identidad del singleton de la GPU:** cadena bounds-check→`validateTokenSize`→handler confirmada en [§3.52.5](../paper/sec83/sec83-005-3-52-5-ioacceleratorfamily2-cadena-de-validacion-de-tokens-gpu-confirm.md), sin bypass encontrado.

![`validateTokenSize`, función real decompilada, comparando el tamaño del token contra el mínimo exigido por el llamador](../assets/img/ghidra_real_ioaccel2_validatetokensize.png)

![el GOT slot real de AGXGX2 (`0x8140d368`) resolviendo a `0x813be35c`, dentro de `IOAcceleratorFamily2`](../assets/img/ghidra_real_agxgx2_got_slot_ioaccelfamily2.png)

![offset-to-top en cero de la vtable real de `IOAcceleratorFamily2`, confirmando el layout C++ Itanium ABI](../assets/img/ghidra_real_ioaccelfamily2_vtable_rtti.png)

![la entrada 244 de esa misma vtable (`+0x3d0`) resuelta a un puntero Thumb real dentro del propio binario](../assets/img/ghidra_real_ioaccelfamily2_vtable_entry244.png)

**El dispatcher real de `AppleSEPUserClient`, encontrado tras cuatro intentos:** parte de la interfaz AP↔SEP de [§3.24](../paper/sec3/sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md); el `assert-abort` en la ruta de error confirma que el framework falla cerrado, no en silencio.

![`externalMethod` real de `AppleSEPUserClient`, con el salto final hacia el slot GOT sin mapear](../assets/img/ghidra_real_sepuserclient_externalmethod.png)

![la tabla `sMethods` real, con sus catorce punteros resueltos a direcciones de código reales](../assets/img/ghidra_real_sepuserclient_smethods_table.png)

![el stub de assert-abort de `externalMethod`, con la ruta de fuente real de Apple (`SEPUserClient.cpp`) y el string `REQUIRE fail`](../assets/img/ghidra_real_sepuserclient_assert_abort.png)

**`AppleImage4`: la corrección del vtable slot, dos veces reverificada:** el error real no fue de lectura sino de comparar contra el kernelcache de un build equivocado, ver la vtable del despacho `+0x88` en [§3.7.2](../paper/sec3/sec3-013-3-7-2-intento-de-localizar-la-vtable-real-del-despacho-0x88-resultado-.md).

![el GOT slot real de `AppleImage4` (`0x80e05120`) resolviendo a `__ZTV12IOUserClient`, confirmado contra el kernelcache del build correcto](../assets/img/ghidra_real_appleimage4_vtable_slot.png)

**`ApplePPMUserClient::setBudget`, sin validación, y la función de admisión a la que se propaga:** candidato real documentado en [§3.52.12](../paper/sec83/sec83-011-3-52-12-appleppm-setbudget-escribe-un-valor-de-userland-sin-validar-si.md), con techo bajo: el valor sin validar solo acota una comparación aritmética, nunca indexa memoria.

![`setBudget` real decompilado: el valor llega de userland y se escribe sin mínimo, máximo ni chequeo de privilegio](../assets/img/ghidra_real_appleppm_setbudget_function.png)

![la lógica de decisión de presupuesto de `ApplePPM`, con las ramas `"No activ..."`/`"YES: Adm..."` reales](../assets/img/ghidra_real_appleppm_setbudget_logic.png)

![la función de admisión de energía a la que se propaga el valor sin validar, confirmando que solo alimenta una comparación aritmética](../assets/img/ghidra_real_appleppm_admission_function.png)

**`AppleARMPlatform`: la corrección del método PIC y el nombre real de la propiedad gateadora:** resuelto en [§3.52.7](../paper/sec83/sec83-007-3-52-7-applearmplatform-registro-de-userclient-gateado-por-propiedad-d.md): el gate no es un flag de depuración, es `"reg"`, la propiedad estándar de device-tree.

![la resolución PIC corregida: `ldr r1,[literal]` + `add r1,pc` resolviendo al string real `"reg"`, no una propiedad de depuración](../assets/img/ghidra_real_armiic_pic_property_resolution.png)

![el dispatcher de selectores de `AppleARMFabricTrace`, con manejo seguro del caso `default` y su string de error real](../assets/img/ghidra_real_armplatform_selector_dispatch.png)

**`pairedunlockd`: las dos funciones nuevas, el candidato más fuerte encontrado para el parche de CVE-2020-27951 (sin confirmar del todo, como se cuenta más abajo):** parte de la investigación de localización de [§8.1](../paper/14-8-1-pista-de-investigacion-novedosa-cve-2020-27951-sin-writeup-publico.md)-[§8.2](../paper/15-8-2-resultado-del-diff-6-2-9-vs-6-3-localizacion-negativa-pero-informativa.md).

![`_SSEGetEntangledAuthorizationRandom`, función real y nueva en el build 6.3, ausente en 6.2.9](../assets/img/ghidra_real_pairedunlockd_entangled_auth.png)

![`_SSEUseEntangledAuthorizationRandom`, la función hermana, con el magic `'SSEc'` y la llamada a `IOConnectCallStructMethod`](../assets/img/ghidra_real_pairedunlockd_use_entangled_auth.png)

**`LSKDIOKit`: la segunda capa de ofuscación, encontrada al desofuscar la primera:** el mismo binario de [§3.51](../paper/sec3/sec3-056-3-51-lskdiokit-el-unico-binario-del-catalogo-analizado-con-ofuscacion.md), con un segundo dispatcher anidado detrás del primero.

![la aritmética ofuscada real de un segundo dispatcher (`FUN_80f4298c`), con las mismas constantes mágicas de 32 bits](../assets/img/ghidra_real_lskdiokit_obfuscated_dispatch_v2.png)

![la llamada indirecta anidada de ese mismo dispatcher, saltando a una segunda tabla también calculada por aritmética ofuscada](../assets/img/ghidra_real_lskdiokit_nested_dispatcher2.png)

**`IOSurfaceRootUserClient`, selector 30: la sospecha de fuga de KASLR, refutada por código:** cierre completo de la hipótesis en [§3.52.1.1](../paper/sec83/sec83-001-3-52-1-1-iosurfacerootuserclient-tabla-de-44-selectores-localizada-val.md), tras decompilar la función callee que faltaba.

![la función real detrás del selector 30, escribiendo `structureVariableOutputData` (no un puntero crudo de kernel) en el campo de salida](../assets/img/ghidra_real_iosurface_sel30_refuted.png)

**El motor de sandbox, el bounds-check real del dispatcher de filtros:** el mismo motor SBPL de [§3.9](../paper/sec3/sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md)/[§3.15](../paper/sec3/sec3-020-3-15-primer-reversing-de-codigo-real-de-amfi-y-sandbox-hasta-ahora-sol.md), con el rango de `filter_id` acotado antes de despachar.

![el chequeo `0x44 < uVar25-1` real del motor SBPL, justo antes del `switch` de los 69 `filter_id`](../assets/img/ghidra_real_sandbox_filter_dispatcher_boundscheck.png)

**`AppleEffaceableStorageUserClient`: los tres gates reales, en cascada:**

![el dispatcher real (`externalMethod`), con el gate 1 de root incondicional antes de cualquier selector](../assets/img/ghidra_real_effaceablestorage_dispatcher_gates.png)

![el `switch` de los doce selectores reales, con el caso 4 (`format`) gateado por el flag `SecureRoot`](../assets/img/ghidra_real_effaceablestorage_switch_cases.png)

Lo que este kext gestiona es una región reservada del almacenamiento flash pensada para guardar material criptográfico (claves y nonces de protección de datos) que debe poder borrarse de forma segura e irreversible sin borrar todo el disco entero; es la contraparte funcional del borrado de fábrica o de invalidar una clase de protección de datos completa. A diferencia de casi todos los demás `UserClient` vistos hasta ahora, no usa una tabla de dispatch por struct: es un único `switch` manual de doce casos, cada uno identificado por su propio string de validación, protegido por tres comprobaciones en cascada antes de llegar a cualquier handler: privilegio de root, un flag de estado seguro que falla cerrado si la consulta misma falla, y un tercer gate específico que además re-protege por dentro la operación más destructiva, el borrado completo.

**`CoreAnalyticsUserClient::checkEntitlement`, un gate duro de verdad:** uno de los tres candidatos de telemetría cerrados en [§3.52.9](../paper/sec83/sec83-008-3-52-9-coreanalyticsfamily-iocecfamily-ioreportfamily-reversing-real-s.md); si el entitlement falla, la clase ni siquiera termina de construirse.

![la función real que exige `com.apple.iokit.CoreAnalytics.user` antes de construir la clase](../assets/img/ghidra_real_coreanalytics_checkentitlement.png)

**`AppleDialogPMU`: el string de logging de selector que resolvía el hueco del dispatcher:** el PMU/regulador de energía del mismo grupo que `ApplePPM` en [§3.52.12](../paper/sec83/sec83-011-3-52-12-appleppm-setbudget-escribe-un-valor-de-userland-sin-validar-si.md); delega en el `IOExternalMethodDispatch` genérico del framework.

![la función real que emite `"%s::%s() selector=..."`, localizada tras forzar el desensamblado Thumb sobre el hueco](../assets/img/ghidra_real_dialogpmu_externalmethod_logging.png)

**`DiskImages`/`KDIURL`: el trampolín de asignación y el caller real del bug de `strchr`:** el primer bug de memoria real de toda la investigación, confirmado y acotado en [§3.52.14](../paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md).

![el trampolín `KDIURL::alloc()` real, con `movs r0,#0x68` confirmando el tamaño exacto del objeto](../assets/img/ghidra_real_diskimages_kdiurl_alloc.png)

![la función de 2.378 bytes que construye el objeto `IOStreamFamily`/URL, completamente decompilada](../assets/img/ghidra_real_diskimages_iostream_url_function.png)

**El bus HDQ del chip de medición de batería, recuperado tras el bug de alineación PIC-Thumb:** cerrado en [§3.52.15](../paper/sec83/sec83-014-3-52-15-applehdqgasgaugecontrol-primitivas-de-bus-decompiladas-candida.md): el "sin lógica" inicial era un bug de la herramienta, no del binario.

![la primitiva real de transferencia bit-a-bit del bus HDQ, con sus reintentos y fallback a modo "collate"](../assets/img/ghidra_real_hdqgasgauge_bitbang_primitive.png)

**El driver táctil, la clase hermana con su propio constructor:** `AppleMultitouchTimestampSyncUC`, cubierto junto al resto del grupo táctil en [§3.52.16](../paper/sec83/sec83-015-3-52-16-applemultitouchspi-appleinputdevicesupport-check-de-longitud-c.md).

![el constructor real de `AppleMultitouchTimestampSyncUC`, con el string de la clase y la llamada a `OSMetaClass::OSMetaClass`](../assets/img/ghidra_real_multitouch_timestampsync_ctor.png)

**El companion SPI del driver táctil, el check de longitud real:** `AppleMultitouchSPI`, mismo grupo de [§3.52.16](../paper/sec83/sec83-015-3-52-16-applemultitouchspi-appleinputdevicesupport-check-de-longitud-c.md); el check de longitud ocurre antes de cualquier uso del buffer, por disassembly real.

![las ramas de error reales ("ERROR: overrun"/"underrun") que cortan la función antes de construir el buffer de salida](../assets/img/ghidra_real_multitouchspi_length_bounds_check.png)

**El driver de JPEG, confirmado como subclase real de `IOUserClient`:**

![el constructor real de `AppleJPEGDriverUserClient`, con `movs r3,#0x98` y el puntero a la metaclase de `IOUserClient`](../assets/img/ghidra_real_jpegdriveruserclient_ctor.png)

![el slot de vtable real que resuelve `AppleJPEGHal::executeOperation_gated`](../assets/img/ghidra_real_applejpeghal_vtable_executeop.png)

Esa tarde dejé pendiente, por tiempo, encontrar la tabla de despacho real del cliente de JPEG: sabía que usaba el mecanismo antiguo (`getTargetAndMethodForIndex`, sin las strings modernas de `IOExternalMethodDispatch`), pero localizar una tabla de ese formato antiguo a ciegas en un binario sin símbolos no es trivial: el struct tiene campos mezclados, enteros y punteros, y mi primer barrido asumía el tamaño de struct equivocado.

Volví con el tamaño correcto y apareció enseguida: siete entradas reales, separadas exactamente 24 bytes cada una, en `0x81647a08`. Mejor todavía, encontré la propia función que las indexa, el `getTargetAndMethodForIndex` real, y la desensamblé instrucción a instrucción: compara el selector contra 6 y rechaza cualquier valor mayor antes de tocar nada, comprueba que un puntero de contexto no sea nulo, decide a qué objeto despachar según el selector, y calcula la dirección de la entrada multiplicando el selector por 24 exactos, el mismo número que ya había medido a mano en los datos crudos.

De los siete selectores, cinco llevan tamaños de buffer reales y plausibles (88 bytes para una estructura de control pequeña, una página entera de 4096 bytes para los otros dos) que encajan con los nombres de método ya conocidos por los strings de logging. No digo qué selector es cuál nombre exacto (eso sería inventar una correspondencia que no verifiqué), pero la tabla ya no es un hueco en el documento: existe, tiene la forma correcta, y su bounds-check es real.

Lo que hay detrás de esas dos capturas: `AppleJPEGDriver` expone el bloque de hardware dedicado a codificar/decodificar JPEG, despachado por el convenio antiguo de IOKit hacia los métodos públicos de arrancar/parar decodificación y codificación. Antes de tocar DMA, funciones de preparación validan en software la alineación y el tamaño de los buffers que entrega el cliente; la operación física la ejecuta otra clase vía una llamada resuelta por vtable que vive fuera de este kext, en el mecanismo genérico del kernel.

**`IOAVDisplayMemoryUserClient`: la tabla de dispatch de dieciséis entradas:** cubierta en [§3.43](../paper/sec3/sec3-047-3-43-ioavdisplaymemoryuserclient-tabla-de-dispatch-de-16-entradas-4-se.md), con 4 selectores de validación real confirmada y el resto delegando al framework.

![la tabla `IOExternalMethodDispatch` real, con sus punteros de función ya resueltos a direcciones de código](../assets/img/ghidra_real_ioavfamily_dispatch_table.png)

**El patrón de resolución PC-relativa, visto en `IOHIDFamily`:** mismo kext de [§3.52.6](../paper/sec83/sec83-006-3-52-6-iohidfamily-4-tablas-de-dispatch-localizadas-por-codigo-un-cand.md), con 4 tablas de dispatch localizadas por código.

![`ldr r1,[literal]` + `add r1,pc` resolviendo una dirección real de `__DATA`, el mismo patrón usado en todo este trabajo para desofuscar accesos PIC](../assets/img/ghidra_real_iohidfamily_pcrelative_literal.png)

**El último hilo abierto de `LightweightVolumeManager`, recuperado del kernelcache:** validación real confirmada en [§3.52.10](../paper/sec83/sec83-009-3-52-10-lightweightvolumemanager-e-iousbdevicefamily-validacion-real-c.md); el chequeo de límite de partición ocurre antes de escribir cualquier offset.

![las nueve clases reales de LwVM, con sus strings de nombre y el string `"com.apple.private.storage.revoke-access"`](../assets/img/ghidra_real_lwvm_class_strings_table.png)

![la función real `"crosses partition boundary"`, con el clamp-antes-de-escribir confirmado por decompilación](../assets/img/ghidra_real_lwvm_partition_boundary_check.png)

**`AppleFirmwareUpdateKext`: el boot-arg que salta la validación completa de firmware:** candidato gateado documentado en [§3.49.1](../paper/sec3/sec3-055-3-49-1-applefirmwareupdatekext-un-bypass-real-de-validacion-de-firmwar.md), sin confirmar en producción.

![la función real que comprueba `skipFWValidation` y retorna éxito sin validar nada si el boot-arg está presente](../assets/img/ghidra_real_firmwareupdatekext_skipfwvalidation.png)

**El núcleo del kernel (`kernelcache` completo): `_IOMalloc` y `_kalloc` comparten el mismo allocator, y el panic de overflow es real:** esto es lo que acota un tamaño cercano al máximo de 32 bits a denegación de servicio por diseño, no a corrupción de memoria, cada vez que un selector de este catálogo pasa un tamaño sin validar al allocator genérico del kernel.

![`_IOMalloc`, función real y exportada, llamando a la función estática compartida del allocator](../assets/img/ghidra_real_kernelbase_iomalloc_real.png)

![`_kalloc`, llamando literalmente a la misma función estática que `_IOMalloc`](../assets/img/ghidra_real_kernelbase_kalloc_shared_allocator.png)

![el núcleo del allocator compartido, con 413 referencias cruzadas reales y el `panic("overflow detec...")` explícito antes de cualquier redondeo a página](../assets/img/ghidra_real_kernelbase_shared_allocator_core.png)

**`LwVMUserClient` y la clase hermana del driver táctil, el vtable del superclass confirmado byte a byte:** confirma, dentro del mismo [§3.52.10](../paper/sec83/sec83-009-3-52-10-lightweightvolumemanager-e-iousbdevicefamily-validacion-real-c.md), que `AppleLisaHIDEventDriver` extiende `IOHIDEventDriver` tal y como ya se había deducido por nombre.

![los bytes crudos `b8 cc 6e 80` del slot de superclase, LE = `0x806eccb8`, el puntero real a `IOHIDEventDriver`](../assets/img/ghidra_real_lisahideventdriver_vtable_superclass.png)

**ECG, el hilo tratado con más cuidado que ningún otro:** el relato completo de por qué este hallazgo se trató con un cuidado distinto al resto, al tocar datos de salud reales, está en el capítulo siguiente, [«El hilo que traté con más cuidado que ningún otro»](18-el-hilo-que-trato-con-mas-cuidado-que-ningun-otro-ecg.md).

![`+[HDElectrocardiogramSessionServer_requiredEntitlements]`, función real en la dirección exacta documentada](../assets/img/ghidra_real_healthdaemon_ecg_requiredentitlements.png)

![`+[HDElectrocardiogramSessionServer_validateConfiguration:client:error:]`, función real adyacente](../assets/img/ghidra_real_healthdaemon_ecg_validateconfig.png)
