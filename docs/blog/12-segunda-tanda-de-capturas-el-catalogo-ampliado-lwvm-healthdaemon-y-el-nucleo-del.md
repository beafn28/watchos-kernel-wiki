## Capturas de Ghidra (grupo 2): catálogo ampliado

Las cuarenta y una imágenes de este bloque corresponden a los hallazgos descritos en el resto de este texto, a partir de aquí. Igual que las anteriores, son capturas reales de pantalla sobre Ghidra con cada binario importado y analizado. Tres de ellas (LwVM, HealthDaemon/NanoHealthDaemon y el propio kernelcache para `_IOMalloc`/`_kalloc`) requirieron re-extraer el binario correspondiente directamente del kernelcache o del dyld shared cache, porque el `.bin` aislado que había usado en el análisis original ya no existía en disco.

**`IOAcceleratorFamily2`: validación real y la identidad del singleton de la GPU:** cadena bounds-check→`validateTokenSize`→handler confirmada en [§3.52.5](../paper/sec83/sec83-005-3-52-5-ioacceleratorfamily2-cadena-de-validacion-de-tokens-gpu-confirm.md), sin bypass encontrado.

La primera pieza de esa cadena es `validateTokenSize`: la función que comprueba que el tamaño del token que entrega el cliente alcanza el mínimo que el llamador exige antes de procesarlo. La captura la muestra decompilada, con esa comparación como primer paso de la función, no enterrada más adelante.

![`validateTokenSize`, función real decompilada, comparando el tamaño del token contra el mínimo exigido por el llamador](../assets/img/ghidra_real_ioaccel2_validatetokensize.png)

Buena parte del trabajo de esta GPU fue establecer con certeza a qué clase pertenecía cada singleton. El slot GOT de `AGXGX2` (`0x8140d368`) resuelve a `0x813be35c`, una dirección que cae dentro del rango de `IOAcceleratorFamily2`: eso confirma que el singleton no es código de kernel-base sin reclamar, sino una vtable real de ese kext concreto.

![el GOT slot real de AGXGX2 (`0x8140d368`) resolviendo a `0x813be35c`, dentro de `IOAcceleratorFamily2`](../assets/img/ghidra_real_agxgx2_got_slot_ioaccelfamily2.png)

El offset-to-top en cero al principio de la vtable confirma que el layout sigue el C++ Itanium ABI estándar: es una vtable de clase base real, lo que permite contar sus entradas con confianza en vez de adivinar dónde empieza y acaba.

![offset-to-top en cero de la vtable real de `IOAcceleratorFamily2`, confirmando el layout C++ Itanium ABI](../assets/img/ghidra_real_ioaccelfamily2_vtable_rtti.png)

Con la vtable localizada, la entrada 244 (`+0x3d0`), la que estaba en disputa, resuelve a un puntero Thumb real dentro del propio binario: no apunta fuera del kext, lo que cierra la identificación de ese slot concreto.

![la entrada 244 de esa misma vtable (`+0x3d0`) resuelta a un puntero Thumb real dentro del propio binario](../assets/img/ghidra_real_ioaccelfamily2_vtable_entry244.png)

**El dispatcher real de `AppleSEPUserClient`, encontrado tras cuatro intentos:** parte de la interfaz AP↔SEP de [§3.24](../paper/sec3/sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md); el `assert-abort` en la ruta de error confirma que el framework falla cerrado, no en silencio.

El `externalMethod` real de `AppleSEPUserClient` fue de los más difíciles de localizar: Ghidra nunca desensambló esa región por sí solo. La captura muestra la función ya recuperada, con el salto final hacia el slot GOT sin mapear que marca el límite del binario aislado (la ruta de despacho continúa en código del kernel que no está en este `.bin`).

![`externalMethod` real de `AppleSEPUserClient`, con el salto final hacia el slot GOT sin mapear](../assets/img/ghidra_real_sepuserclient_externalmethod.png)

La tabla `sMethods` es la que lista los métodos que el cliente puede invocar. Aquí está con sus catorce punteros resueltos a direcciones de código reales, no a huecos: eso confirma que las catorce entradas corresponden a handlers que existen de verdad en el binario.

![la tabla `sMethods` real, con sus catorce punteros resueltos a direcciones de código reales](../assets/img/ghidra_real_sepuserclient_smethods_table.png)

El detalle que confirma que el gating es real y no cosmético es el stub de assert-abort en la ruta de error: conserva la ruta de fuente original de Apple (`SEPUserClient.cpp`) y el string `REQUIRE fail`. Si una comprobación falla, el framework aborta ahí mismo, no sigue adelante en silencio.

![el stub de assert-abort de `externalMethod`, con la ruta de fuente real de Apple (`SEPUserClient.cpp`) y el string `REQUIRE fail`](../assets/img/ghidra_real_sepuserclient_assert_abort.png)

**`AppleImage4`: la corrección del vtable slot, dos veces reverificada:** el error real no fue de lectura sino de comparar contra el kernelcache de un build equivocado, ver la vtable del despacho `+0x88` en [§3.7.2](../paper/sec3/sec3-013-3-7-2-intento-de-localizar-la-vtable-real-del-despacho-0x88-resultado-.md).

El slot GOT de `AppleImage4` (`0x80e05120`) resuelve limpiamente a `__ZTV12IOUserClient`, la vtable real de `IOUserClient`, pero solo cuando se compara contra el kernelcache del build correcto (el 5.0 del binario, no el 6.3 con el que se había cotejado por error en un primer intento). La captura muestra esa resolución ya verificada contra el build que toca: la lectura original de §3.7.2 era correcta desde el principio.

![el GOT slot real de `AppleImage4` (`0x80e05120`) resolviendo a `__ZTV12IOUserClient`, confirmado contra el kernelcache del build correcto](../assets/img/ghidra_real_appleimage4_vtable_slot.png)

**`ApplePPMUserClient::setBudget`, sin validación, y la función de admisión a la que se propaga:** candidato real documentado en [§3.52.12](../paper/sec83/sec83-011-3-52-12-appleppm-setbudget-escribe-un-valor-de-userland-sin-validar-si.md), con techo bajo: el valor sin validar solo acota una comparación aritmética, nunca indexa memoria.

`setBudget` recibe un valor de userland y lo escribe sin comprobar mínimo, máximo ni privilegio: ahí está la ausencia de validación, visible en el decompilado. Es un candidato real, pero su alcance hay que medirlo siguiendo adónde va ese valor, que es lo que muestran las dos capturas siguientes.

![`setBudget` real decompilado: el valor llega de userland y se escribe sin mínimo, máximo ni chequeo de privilegio](../assets/img/ghidra_real_appleppm_setbudget_function.png)

La lógica de decisión de presupuesto de `ApplePPM` es adonde llega primero ese valor: las ramas reales `"No activ..."`/`"YES: Adm..."` son las que deciden si se admite o no una política de energía. Es una decisión de admisión, no un acceso a memoria.

![la lógica de decisión de presupuesto de `ApplePPM`, con las ramas `"No activ..."`/`"YES: Adm..."` reales](../assets/img/ghidra_real_appleppm_setbudget_logic.png)

Y la función de admisión final, a la que se propaga el valor, confirma el techo del hallazgo: el valor sin validar solo alimenta una comparación aritmética. Nunca se usa para indexar memoria, así que el impacto queda acotado a manipulación de política de energía (un DoS de periférico, en el peor caso), no a corrupción de memoria.

![la función de admisión de energía a la que se propaga el valor sin validar, confirmando que solo alimenta una comparación aritmética](../assets/img/ghidra_real_appleppm_admission_function.png)

**`AppleARMPlatform`: la corrección del método PIC y el nombre real de la propiedad gateadora:** resuelto en [§3.52.7](../paper/sec83/sec83-007-3-52-7-applearmplatform-registro-de-userclient-gateado-por-propiedad-d.md): el gate no es un flag de depuración, es `"reg"`, la propiedad estándar de device-tree.

Mi hipótesis inicial era que el `UserClient` estaba gateado por una propiedad de depuración, lo que lo habría hecho mucho más interesante. Al resolver bien el acceso PIC (`ldr r1,[literal]` + `add r1,pc`) el string al que apunta es `"reg"`: la propiedad estándar de registros del nodo de device-tree, no un flag de build. La captura muestra esa resolución corregida, que es lo que refuta mi propia hipótesis.

![la resolución PIC corregida: `ldr r1,[literal]` + `add r1,pc` resolviendo al string real `"reg"`, no una propiedad de depuración](../assets/img/ghidra_real_armiic_pic_property_resolution.png)

El dispatcher de selectores de `AppleARMFabricTrace` quedó, en el mismo kext, con un manejo seguro del caso `default`: si llega un selector fuera de rango, cae en una rama de error con su propio string, no en comportamiento indefinido.

![el dispatcher de selectores de `AppleARMFabricTrace`, con manejo seguro del caso `default` y su string de error real](../assets/img/ghidra_real_armplatform_selector_dispatch.png)

**`pairedunlockd`: las dos funciones nuevas, el candidato más fuerte encontrado para el parche de CVE-2020-27951 (sin confirmar del todo, como se cuenta más abajo):** parte de la investigación de localización de [§8.1](../paper/14-8-1-pista-de-investigacion-novedosa-cve-2020-27951-sin-writeup-publico.md)-[§8.2](../paper/15-8-2-resultado-del-diff-6-2-9-vs-6-3-localizacion-negativa-pero-informativa.md).

La primera de las dos funciones nuevas es `_SSEGetEntangledAuthorizationRandom`: existe en el build 6.3 y está ausente en el 6.2.9 inmediatamente anterior. Esa aparición entre dos builds consecutivos es justo el tipo de diferencia que buscaba al rastrear dónde se aplicó el parche del CVE.

![`_SSEGetEntangledAuthorizationRandom`, función real y nueva en el build 6.3, ausente en 6.2.9](../assets/img/ghidra_real_pairedunlockd_entangled_auth.png)

Su función hermana, `_SSEUseEntangledAuthorizationRandom`, lleva el magic `'SSEc'` y una llamada a `IOConnectCallStructMethod`: es decir, habla con el SEP a través de un `UserClient`. El par de funciones, nuevas y relacionadas con autorización, es el candidato más fuerte que encontré para el parche, aunque sin confirmar del todo que sea exactamente ese cambio el que cierra el CVE.

![`_SSEUseEntangledAuthorizationRandom`, la función hermana, con el magic `'SSEc'` y la llamada a `IOConnectCallStructMethod`](../assets/img/ghidra_real_pairedunlockd_use_entangled_auth.png)

**`LSKDIOKit`: la segunda capa de ofuscación, encontrada al desofuscar la primera:** el mismo binario de [§3.51](../paper/sec3/sec3-056-3-51-lskdiokit-el-unico-binario-del-catalogo-analizado-con-ofuscacion.md), con un segundo dispatcher anidado detrás del primero.

Al desofuscar el primer dispatcher apareció un segundo, `FUN_80f4298c`, con las mismas constantes mágicas de 32 bits y la misma aritmética: la ofuscación no era de una capa, sino anidada. La captura muestra ese segundo dispatcher con su propia aritmética ofuscada, idéntica en técnica a la primera.

![la aritmética ofuscada real de un segundo dispatcher (`FUN_80f4298c`), con las mismas constantes mágicas de 32 bits](../assets/img/ghidra_real_lskdiokit_obfuscated_dispatch_v2.png)

Y la llamada indirecta de ese mismo dispatcher salta a una segunda tabla, también calculada por aritmética ofuscada en vez de direccionada directamente: es el mecanismo de ofuscación aplicado sobre sí mismo, dos niveles de indirección calculada.

![la llamada indirecta anidada de ese mismo dispatcher, saltando a una segunda tabla también calculada por aritmética ofuscada](../assets/img/ghidra_real_lskdiokit_nested_dispatcher2.png)

**`IOSurfaceRootUserClient`, selector 30: la sospecha de fuga de KASLR, refutada por código:** cierre completo de la hipótesis en [§3.52.1.1](../paper/sec83/sec83-001-3-52-1-1-iosurfacerootuserclient-tabla-de-44-selectores-localizada-val.md), tras decompilar la función callee que faltaba.

La sospecha era que el selector 30 devolvía un puntero crudo de kernel al cliente, lo que sería una fuga de KASLR. Al decompilar la función callee que faltaba, el campo de salida resulta ser `structureVariableOutputData` (bytes serializados de un `OSObject`), no un puntero crudo. La captura es esa función escribiendo el campo correcto: refuta la hipótesis con código, no la deja como sospecha abierta.

![la función real detrás del selector 30, escribiendo `structureVariableOutputData` (no un puntero crudo de kernel) en el campo de salida](../assets/img/ghidra_real_iosurface_sel30_refuted.png)

**El motor de sandbox, el bounds-check real del dispatcher de filtros:** el mismo motor SBPL de [§3.9](../paper/sec3/sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md)/[§3.15](../paper/sec3/sec3-020-3-15-primer-reversing-de-codigo-real-de-amfi-y-sandbox-hasta-ahora-sol.md), con el rango de `filter_id` acotado antes de despachar.

El `filter_id` que llega al dispatcher se acota con el chequeo real `0x44 < uVar25-1` antes de entrar en el `switch` de los 69 casos posibles: cualquier valor fuera de ese rango se rechaza antes de tocar la tabla de filtros, no después.

![el chequeo `0x44 < uVar25-1` real del motor SBPL, justo antes del `switch` de los 69 `filter_id`](../assets/img/ghidra_real_sandbox_filter_dispatcher_boundscheck.png)

**`AppleEffaceableStorageUserClient`: los tres gates reales, en cascada:**

Lo que este kext gestiona es una región reservada del almacenamiento flash pensada para guardar material criptográfico (claves y nonces de protección de datos) que debe poder borrarse de forma segura e irreversible sin borrar todo el disco entero; es la contraparte funcional del borrado de fábrica o de invalidar una clase de protección de datos completa. A diferencia de casi todos los demás `UserClient` vistos hasta ahora, no usa una tabla de dispatch por struct: es un único `switch` manual de doce casos, cada uno identificado por su propio string de validación, protegido por tres comprobaciones en cascada antes de llegar a cualquier handler.

La primera de esas comprobaciones es el `externalMethod` real, con el gate 1 de root incondicional antes de que se evalúe cualquier selector: sin privilegio de root, ningún caso del switch se alcanza.

![el dispatcher real (`externalMethod`), con el gate 1 de root incondicional antes de cualquier selector](../assets/img/ghidra_real_effaceablestorage_dispatcher_gates.png)

El `switch` de los doce selectores reales muestra, además, un tercer gate específico sobre el caso más destructivo: el caso 4 (`format`, el borrado completo) está protegido por un flag `SecureRoot` adicional, por encima del gate de root general.

![el `switch` de los doce selectores reales, con el caso 4 (`format`) gateado por el flag `SecureRoot`](../assets/img/ghidra_real_effaceablestorage_switch_cases.png)

**`CoreAnalyticsUserClient::checkEntitlement`, un gate duro de verdad:** uno de los tres candidatos de telemetría cerrados en [§3.52.9](../paper/sec83/sec83-008-3-52-9-coreanalyticsfamily-iocecfamily-ioreportfamily-reversing-real-s.md); si el entitlement falla, la clase ni siquiera termina de construirse.

La comprobación de entitlement en `CoreAnalyticsUserClient` ocurre antes de que la clase termine de construirse, no después: si el proceso que la instancia no tiene `com.apple.iokit.CoreAnalytics.user`, la construcción falla directamente. La captura muestra esa función exigiendo el entitlement en ese punto exacto.

![la función real que exige `com.apple.iokit.CoreAnalytics.user` antes de construir la clase](../assets/img/ghidra_real_coreanalytics_checkentitlement.png)

**`AppleDialogPMU`: el string de logging de selector que resolvía el hueco del dispatcher:** el PMU/regulador de energía del mismo grupo que `ApplePPM` en [§3.52.12](../paper/sec83/sec83-011-3-52-12-appleppm-setbudget-escribe-un-valor-de-userland-sin-validar-si.md); delega en el `IOExternalMethodDispatch` genérico del framework.

El hueco en el dispatcher de `AppleDialogPMU` se cerró al forzar el desensamblado Thumb sobre esa región, lo que reveló la función que emite el string de logging `"%s::%s() selector=..."`: ese string de depuración fue el que confirmó que el kext delega en el mecanismo genérico `IOExternalMethodDispatch`, no en lógica propia.

![la función real que emite `"%s::%s() selector=..."`, localizada tras forzar el desensamblado Thumb sobre el hueco](../assets/img/ghidra_real_dialogpmu_externalmethod_logging.png)

**`DiskImages`/`KDIURL`: el trampolín de asignación y el caller real del bug de `strchr`:** el primer bug de memoria real de toda la investigación, confirmado y acotado en [§3.52.14](../paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md).

El trampolín `KDIURL::alloc()` fue la pieza que permitió identificar con certeza la clase: el `movs r0,#0x68` confirma el tamaño exacto de la instancia (0x68 bytes), el mismo método de trampolín de metaclase usado en el resto de este catálogo para resolver vtables.

![el trampolín `KDIURL::alloc()` real, con `movs r0,#0x68` confirmando el tamaño exacto del objeto](../assets/img/ghidra_real_diskimages_kdiurl_alloc.png)

La función de 2.378 bytes que construye el objeto a partir de los 9 campos `KDIURL*` está completamente decompilada en esta captura: es el caller directo de la función con el bug, confirmado por dos motores de desensamblado independientes.

![la función de 2.378 bytes que construye el objeto `IOStreamFamily`/URL, completamente decompilada](../assets/img/ghidra_real_diskimages_iostream_url_function.png)

**El bus HDQ del chip de medición de batería, recuperado tras el bug de alineación PIC-Thumb:** cerrado en [§3.52.15](../paper/sec83/sec83-014-3-52-15-applehdqgasgaugecontrol-primitivas-de-bus-decompiladas-candida.md): el "sin lógica" inicial era un bug de la herramienta, no del binario.

El "sin lógica" que parecía mostrar este bus al principio era un bug de la propia herramienta de desensamblado, no del binario: una vez corregido el desalineamiento PIC-Thumb, apareció la primitiva real de transferencia bit-a-bit del bus HDQ, con sus reintentos y su fallback a modo "collate" cuando la transferencia normal falla.

![la primitiva real de transferencia bit-a-bit del bus HDQ, con sus reintentos y fallback a modo "collate"](../assets/img/ghidra_real_hdqgasgauge_bitbang_primitive.png)

**El driver táctil, la clase hermana con su propio constructor:** `AppleMultitouchTimestampSyncUC`, cubierto junto al resto del grupo táctil en [§3.52.16](../paper/sec83/sec83-015-3-52-16-applemultitouchspi-appleinputdevicesupport-check-de-longitud-c.md).

`AppleMultitouchTimestampSyncUC` es la clase hermana del driver táctil principal, con su propio constructor real: el string del nombre de la clase y la llamada a `OSMetaClass::OSMetaClass` confirman que es una clase independiente registrada por derecho propio, no un alias de otra.

![el constructor real de `AppleMultitouchTimestampSyncUC`, con el string de la clase y la llamada a `OSMetaClass::OSMetaClass`](../assets/img/ghidra_real_multitouch_timestampsync_ctor.png)

**El companion SPI del driver táctil, el check de longitud real:** `AppleMultitouchSPI`, mismo grupo de [§3.52.16](../paper/sec83/sec83-015-3-52-16-applemultitouchspi-appleinputdevicesupport-check-de-longitud-c.md); el check de longitud ocurre antes de cualquier uso del buffer, por disassembly real.

En el companion SPI del driver táctil, el check de longitud ocurre antes de cualquier uso del buffer, confirmado por disassembly real: las ramas de error `"ERROR: overrun"`/`"underrun"` cortan la función antes de que se construya el buffer de salida, no después de escribirlo.

![las ramas de error reales ("ERROR: overrun"/"underrun") que cortan la función antes de construir el buffer de salida](../assets/img/ghidra_real_multitouchspi_length_bounds_check.png)

**El driver de JPEG, confirmado como subclase real de `IOUserClient`:**

El constructor de `AppleJPEGDriverUserClient` confirma su herencia por código, no por suposición: el `movs r3,#0x98` fija el tamaño de instancia y el puntero a la metaclase de `IOUserClient` demuestra la relación de herencia directamente en el binario.

![el constructor real de `AppleJPEGDriverUserClient`, con `movs r3,#0x98` y el puntero a la metaclase de `IOUserClient`](../assets/img/ghidra_real_jpegdriveruserclient_ctor.png)

El slot de vtable que resuelve a `AppleJPEGHal::executeOperation_gated` es el punto donde la operación física de codificar/decodificar se ejecuta de verdad, resuelta por vtable hacia una clase que vive fuera de este kext aislado.

![el slot de vtable real que resuelve `AppleJPEGHal::executeOperation_gated`](../assets/img/ghidra_real_applejpeghal_vtable_executeop.png)

Esa tarde dejé pendiente, por tiempo, encontrar la tabla de despacho real del cliente de JPEG: sabía que usaba el mecanismo antiguo (`getTargetAndMethodForIndex`, sin las strings modernas de `IOExternalMethodDispatch`), pero localizar una tabla de ese formato antiguo a ciegas en un binario sin símbolos no es trivial: el struct tiene campos mezclados, enteros y punteros, y mi primer barrido asumía el tamaño de struct equivocado.

Volví con el tamaño correcto y apareció enseguida: siete entradas reales, separadas exactamente 24 bytes cada una, en `0x81647a08`. Mejor todavía, encontré la propia función que las indexa, el `getTargetAndMethodForIndex` real, y la desensamblé instrucción a instrucción: compara el selector contra 6 y rechaza cualquier valor mayor antes de tocar nada, comprueba que un puntero de contexto no sea nulo, decide a qué objeto despachar según el selector, y calcula la dirección de la entrada multiplicando el selector por 24 exactos, el mismo número que ya había medido a mano en los datos crudos.

De los siete selectores, cinco llevan tamaños de buffer reales y plausibles (88 bytes para una estructura de control pequeña, una página entera de 4096 bytes para los otros dos) que encajan con los nombres de método ya conocidos por los strings de logging. No digo qué selector es cuál nombre exacto (eso sería inventar una correspondencia que no verifiqué), pero la tabla ya no es un hueco en el documento: existe, tiene la forma correcta, y su bounds-check es real.

Lo que hay detrás de esas dos capturas: `AppleJPEGDriver` expone el bloque de hardware dedicado a codificar/decodificar JPEG, despachado por el convenio antiguo de IOKit hacia los métodos públicos de arrancar/parar decodificación y codificación. Antes de tocar DMA, funciones de preparación validan en software la alineación y el tamaño de los buffers que entrega el cliente; la operación física la ejecuta otra clase vía una llamada resuelta por vtable que vive fuera de este kext, en el mecanismo genérico del kernel.

**`IOAVDisplayMemoryUserClient`: la tabla de dispatch de dieciséis entradas:** cubierta en [§3.43](../paper/sec3/sec3-047-3-43-ioavdisplaymemoryuserclient-tabla-de-dispatch-de-16-entradas-4-se.md), con 4 selectores de validación real confirmada y el resto delegando al framework.

La tabla de dieciséis entradas de `IOAVDisplayMemoryUserClient` está ya resuelta: cada puntero de función apunta a una dirección de código real, de las cuales 4 selectores tienen validación real confirmada y el resto delega al framework genérico.

![la tabla `IOExternalMethodDispatch` real, con sus punteros de función ya resueltos a direcciones de código](../assets/img/ghidra_real_ioavfamily_dispatch_table.png)

**El patrón de resolución PC-relativa, visto en `IOHIDFamily`:** mismo kext de [§3.52.6](../paper/sec83/sec83-006-3-52-6-iohidfamily-4-tablas-de-dispatch-localizadas-por-codigo-un-cand.md), con 4 tablas de dispatch localizadas por código.

El mismo patrón de resolución PC-relativa usado en todo este trabajo para desofuscar accesos PIC (`ldr r1,[literal]` + `add r1,pc`) aparece también en `IOHIDFamily`, resolviendo una dirección real de `__DATA`: es lo que permitió localizar las 4 tablas de dispatch de este kext por código, no por suposición de offsets.

![`ldr r1,[literal]` + `add r1,pc` resolviendo una dirección real de `__DATA`, el mismo patrón usado en todo este trabajo para desofuscar accesos PIC](../assets/img/ghidra_real_iohidfamily_pcrelative_literal.png)

**El último hilo abierto de `LightweightVolumeManager`, recuperado del kernelcache:** validación real confirmada en [§3.52.10](../paper/sec83/sec83-009-3-52-10-lightweightvolumemanager-e-iousbdevicefamily-validacion-real-c.md); el chequeo de límite de partición ocurre antes de escribir cualquier offset.

Este binario de `LightweightVolumeManager` tuvo que re-extraerse directamente del kernelcache porque el `.bin` aislado del análisis original ya no existía en disco. Recuperadas, las nueve clases reales de LwVM aparecen con sus strings de nombre, junto al string del entitlement `"com.apple.private.storage.revoke-access"` que gatea el acceso privilegiado.

![las nueve clases reales de LwVM, con sus strings de nombre y el string `"com.apple.private.storage.revoke-access"`](../assets/img/ghidra_real_lwvm_class_strings_table.png)

El hilo abierto de este kext era si el chequeo de límite de partición ocurría antes o después de escribir el offset. La función real `"crosses partition boundary"` resuelve la duda por decompilación directa: el clamp ocurre antes de escribir, no después.

![la función real `"crosses partition boundary"`, con el clamp-antes-de-escribir confirmado por decompilación](../assets/img/ghidra_real_lwvm_partition_boundary_check.png)

**`AppleFirmwareUpdateKext`: el boot-arg que salta la validación completa de firmware:** candidato gateado documentado en [§3.49.1](../paper/sec3/sec3-055-3-49-1-applefirmwareupdatekext-un-bypass-real-de-validacion-de-firmwar.md), sin confirmar en producción.

La función de `AppleFirmwareUpdateKext` que comprueba el boot-arg `skipFWValidation` retorna éxito sin validar nada si ese boot-arg está presente: es un bypass real de la validación completa de firmware, confirmado por código, aunque sin confirmar si sobrevive al filtrado de iBoot/AMFI en un dispositivo de producción real.

![la función real que comprueba `skipFWValidation` y retorna éxito sin validar nada si el boot-arg está presente](../assets/img/ghidra_real_firmwareupdatekext_skipfwvalidation.png)

**El núcleo del kernel (`kernelcache` completo): `_IOMalloc` y `_kalloc` comparten el mismo allocator, y el panic de overflow es real:** esto es lo que acota un tamaño cercano al máximo de 32 bits a denegación de servicio por diseño, no a corrupción de memoria, cada vez que un selector de este catálogo pasa un tamaño sin validar al allocator genérico del kernel.

Esto es lo que acota a denegación de servicio, no a corrupción de memoria, cada vez que un selector de este catálogo pasa un tamaño sin validar al allocator genérico del kernel. `_IOMalloc` es una función real y exportada que llama a la función estática compartida del allocator, no a una implementación propia.

![`_IOMalloc`, función real y exportada, llamando a la función estática compartida del allocator](../assets/img/ghidra_real_kernelbase_iomalloc_real.png)

Y `_kalloc` llama literalmente a esa misma función estática: ambas comparten el mismo allocator interno, lo que significa que cualquier protección en uno aplica también al otro.

![`_kalloc`, llamando literalmente a la misma función estática que `_IOMalloc`](../assets/img/ghidra_real_kernelbase_kalloc_shared_allocator.png)

El núcleo de ese allocator compartido tiene 413 referencias cruzadas reales (confirma que es código central, no una ruta aislada) y un `panic("overflow detec...")` explícito antes de cualquier redondeo a página: un tamaño cercano al máximo de 32 bits produce un panic deliberado, no un desbordamiento silencioso.

![el núcleo del allocator compartido, con 413 referencias cruzadas reales y el `panic("overflow detec...")` explícito antes de cualquier redondeo a página](../assets/img/ghidra_real_kernelbase_shared_allocator_core.png)

**`LwVMUserClient` y la clase hermana del driver táctil, el vtable del superclass confirmado byte a byte:** confirma, dentro del mismo [§3.52.10](../paper/sec83/sec83-009-3-52-10-lightweightvolumemanager-e-iousbdevicefamily-validacion-real-c.md), que `AppleLisaHIDEventDriver` extiende `IOHIDEventDriver` tal y como ya se había deducido por nombre.

Ya se había deducido por nombre que `AppleLisaHIDEventDriver` extendía `IOHIDEventDriver`; esta captura lo confirma byte a byte: los bytes crudos `b8 cc 6e 80` del slot de superclase, leídos como little-endian, son `0x806eccb8`, el puntero real a `IOHIDEventDriver`.

![los bytes crudos `b8 cc 6e 80` del slot de superclase, LE = `0x806eccb8`, el puntero real a `IOHIDEventDriver`](../assets/img/ghidra_real_lisahideventdriver_vtable_superclass.png)

**ECG, el hilo tratado con más cuidado que ningún otro:** el relato completo de por qué este hallazgo se trató con un cuidado distinto al resto, al tocar datos de salud reales, está en el capítulo siguiente, [«El hilo que traté con más cuidado que ningún otro»](18-el-hilo-que-trato-con-mas-cuidado-que-ningun-otro-ecg.md).

`+[HDElectrocardiogramSessionServer_requiredEntitlements]` es la función que lista los entitlements exigidos para iniciar una sesión de ECG, localizada en la dirección exacta ya documentada, confirmando que el gating de acceso a este dato de salud es real.

![`+[HDElectrocardiogramSessionServer_requiredEntitlements]`, función real en la dirección exacta documentada](../assets/img/ghidra_real_healthdaemon_ecg_requiredentitlements.png)

Justo al lado, `+[HDElectrocardiogramSessionServer_validateConfiguration:client:error:]` es la función adyacente que valida la configuración de esa misma sesión antes de aceptarla.

![`+[HDElectrocardiogramSessionServer_validateConfiguration:client:error:]`, función real adyacente](../assets/img/ghidra_real_healthdaemon_ecg_validateconfig.png)
