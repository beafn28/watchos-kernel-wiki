### 3.27 `apfs.kext` y `EncryptedBlockStorage`: cadena de cifrado de almacenamiento en reposo

Con `IOCryptoAcceleratorFamily` ([§3.21](sec3-025-3-21-iocryptoacceleratorfamily-aceleracion-criptografica-por-hardware-.md)) y `AppleEffaceableStorage` ([§3.24](sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md)) ya confirmados como piezas de la cadena de cifrado de almacenamiento, faltaban los dos eslabones que la completan: el propio filesystem y la capa de bloque cifrado.

#### `EncryptedBlockStorage`: capa de bloque cifrado

`com.apple.iokit.EncryptedBlockStorage` (`0x81106000`, 32.768 B) confirma **5 clases** (`EncryptedMediaFilter`/`UserClient`, `EffacingMediaFilter`/`UserClient`, y **`EncryptingBlockStorageDevice`**, la de mayor tamaño de instancia, 0x140 bytes, confirmada además por el path de fuente real embebido en un string de assert, `EncryptedBlockStorage-20/EncryptingBlockStorageDevice.cpp:79/177`, incluido el mensaje `"I/O 0x%llx/0x%llx crossing encrypted boundary"`).

Por string se confirma además el consumo directo de **`IOAESAccelerator`** y de `AppleEffaceableStorage`: un segundo consumidor real confirmado del acelerador, junto al ya visto en `AppleMobileApNonce` ([§3.26](sec3-030-3-26-applemobileapnonce-se-cierra-el-circulo-del-apnonce-origen-hash-p.md)). El string `"WARNING: cannot decrypt media key - system trust level too low (0x%08x)"` confirma un check explícito de nivel de confianza del sistema antes de descifrar, con mensaje de log: control presente, no ausente.

#### `apfs.kext`: 8 clases reales, superficie de dispatch de `AppleAPFSUserClient`

`apfs.kext` (`apfs-1412.100.68`, `0x81161000`, 802.816 B) tiene **8 clases C++/IOKit reales** (el recuento exige resolver el `__mod_init_func` real, `0x8121974c`, distinto del puntero a la metaclase y con el contexto Thumb forzado manualmente): `com_apple_filesystems_apfs` (0x58), `AppleAPFSContainer` (0x3b8), `AppleAPFSVolume` (0x1c8), `AppleAPFSUserClient` (0x90), `AppleAPFSVolumeBSDClient` (0x70), `AppleAPFSMedia` (0xa0), `AppleAPFSContainerScheme` (0xf0), `AppleAPFSMediaBSDClient` (0x70).

`AppleAPFSUserClient` tiene una superficie de dispatch mayor de lo esperado, con validación real presente. Un escaneo sistemático de `__DATA,__const` encontró **dos tablas candidatas a `IOExternalMethodDispatch`, de 11 entradas cada una** (stride de 20 bytes, mismo patrón de struct ya confirmado en `AppleImage4UserClient`/`AppleDieTempControllerUserClient`/`FairPlayIOKitUserClient`): Tabla A (`0x8121aa64`–`0x8121ab40`) y Tabla B (`0x8121ad34`–`0x8121ae10`).

Tres handlers de la Tabla B están decompilados: `FUN_81175eec` valida tamaños de estructura de entrada/salida, dos campos de estado internos que deben ser cero, y un rango de tamaño (`0x20000 ≤ tamaño ≤ 0x1000000`, mínimo `≥ 0x400`) sobre un puntero de datos del comando, todo antes de asignar memoria kernel y procesar. Las otras dos son rutinas grandes de parseo de registros/metadatos con validación real de rango (switch sobre un tag de 0 a 0xc, chequeos de tamaño contra límites de hasta 1 MB).

El entitlement `com.apple.private.storage.revoke-access` y dos mensajes genéricos ("needs entitlement") sugieren que al menos parte de la superficie está gateada, sin confirmar si es la totalidad. Sin vulnerabilidad confirmada: decompilar los 21 handlers restantes de la Tabla A, y atribuir y decompilar el resto de la Tabla B, quedan pendientes.

#### Atribución de las tablas A y B: siete técnicas de direccionamiento PIC

Determinar qué clase, `AppleAPFSUserClient` o una de las `*BSDClient`, materializa cada tabla resultó mucho más difícil que localizar las tablas en sí. Siete técnicas independientes de direccionamiento PIC ARM/Thumb-2 se probaron en orden creciente de especificidad:

1. Literal de 32 bits en pool de literales.
2. Xrefs automáticos de Ghidra.
3. Pares `MOVW`/`MOVT` sobre las 207.667 instrucciones de `__text`.
4. `ADR`/`ADD`-PC-relativo.
5. Offset inmediato sobre base `__DATA`.
6. `ADD`/`SUB Rd,PC,#imm` explícito más un escaneo de bytes crudos sobre el archivo completo de 802.816 B (no solo `__text`, incluido `__nl_symbol_ptr`/`__LINKEDIT`).

Las seis dieron cero coincidencias: ausencia verificada sobre el 100% del binario, no una limitación de tiempo.

Comparando el contenido ya decompilado de ambas tablas quedó una pista circunstancial: la Tabla B tiene handlers en promedio 2,5× más grandes (17.752 B de span vs. 7.188 B) con tamaños de struct no alineados a potencia de 2 (44/17/17 bytes, compatibles con UUID+tag empaquetado) y parsing semántico real de metadatos APFS, mientras la Tabla A es más uniforme, con entradas pequeñas y un catch-all totalmente variable: un patrón más compatible con un passthrough simple. Esa inferencia apuntaba, sin confirmar, a Tabla B = `AppleAPFSUserClient`.

7. **Vtable real vía el trampolín `alloc()`.** En vez de seguir buscando una referencia directa a las direcciones de las tablas en todo el binario, se resolvió primero la vtable REAL de cada una de las 8 clases (no la de su `OSMetaClass`, que es la que se obtiene trivialmente), trazando el slot `+0x34` de la vtable de la metaclase: el verdadero `alloc()` de cada clase, que construye el objeto real y fija su vtable propia.

Las 8 direcciones de vtable real: `com_apple_filesystems_apfs`=`0x812198b0`, `AppleAPFSContainer`=`0x81219c44`, `AppleAPFSVolume`=`0x8121a014`, **`AppleAPFSUserClient`=`0x8121a6d0`**, `AppleAPFSVolumeBSDClient`=`0x8121ae98`, `AppleAPFSMedia`=`0x8121b238`, `AppleAPFSContainerScheme`=`0x8121b62c`, `AppleAPFSMediaBSDClient`=`0x8121ba64`.

Escaneando slot a slot la vtable real de `AppleAPFSUserClient` en busca de punteros que caen dentro del propio `__text` del kext, el **slot 209** (`0x8121aa14`, offset `+0x344`) apunta a `FUN_81171a00`, que construye en su cuerpo la expresión `_DAT_81171ac4 + (-0x7ee8e58e) + param_2*0x14`, que se resuelve exactamente a `0x8121aa64 + índice*0x14`: la dirección base de la Tabla A con el stride correcto de 20 bytes. Confirmación estructural adicional: la vtable real de `AppleAPFSUserClient` termina justo en el word anterior a `0x8121aa64`, es decir la Tabla A empieza inmediatamente después de la propia vtable de la clase a la que pertenece.

**Resultado: Tabla A (`0x8121aa64`) = `AppleAPFSUserClient`, confirmado con cita de código exacta**, al revés de lo que apuntaba la inferencia circunstancial de la técnica 6, que señalaba a Tabla B.

Aplicando la misma técnica 7 a los 9 slots con código propio de `AppleAPFSUserClient`, los 7 de `AppleAPFSVolumeBSDClient`, los 33 de `AppleAPFSMediaBSDClient`, y los slots propios de las 5 clases restantes (56 slots revisados en total), **ninguna función alcanzable vía vtable de ninguna de las 8 clases referencia `0x8121ad34`** (la base de la Tabla B).

Esto explica, por primera vez, por qué las seis técnicas anteriores daban cero resultados buscando esa dirección: `0x8121ad34` **nunca existe como valor de 32 bits contiguo en ningún punto del binario**. Se construye en dos piezas (un word relocado en memoria más una constante aditiva horneada en el código) cuya suma solo se materializa en el pseudo-C del decompilador o en tiempo de ejecución, un patrón que ningún escaneo de literales, pares MOVW/MOVT o bytes crudos puede encontrar estructuralmente.

**Límite honesto de la técnica 7, más estrecho que el de las seis anteriores**: solo cubre funciones alcanzables vía slot de vtable. Si el código que referencia la Tabla B es una función auxiliar no-virtual invocada con `bl` directo desde dentro de un método ya identificado (candidatos naturales para un octavo intento: las funciones vecinas de los slots 209/211/213 de `AppleAPFSUserClient`, en el rango `0x811719xx`-`0x81171bxx`), esta técnica no la encuentra.

**Veredicto: Tabla A confirmada como `AppleAPFSUserClient`; Tabla B sigue sin atribuir tras siete técnicas independientes**, con el espacio de búsqueda de un eventual octavo intento ya acotado a llamadas no-virtuales directas, no a un escaneo global. Las 8 vtablas reales (y las 8 direcciones de `alloc()`) quedan documentadas aquí por primera vez, reutilizables para cualquier análisis futuro de este kext.

#### Arquitectura de claves y mitigaciones confirmadas

No hay string literal de "XTS" en la muestra de strings extraída: el modo de cifrado probablemente esté compilado como constante numérica. Sí hay evidencia fuerte de la arquitectura de claves real: `sep_wrapped`, y la familia de strings `AKS new_media_key_wrapped_by_class`/`unwrap_media_key_from_class`/`unwrap_media_key` (AKS = Apple Key Store, el gestor de claves de Data Protection), confirman que **APFS en este dispositivo delega el envoltorio de claves de medio al AKS/SEP, no genera ni gestiona las claves por sí mismo**.

Confirma también dependencia con reintentos de `AppleEffaceableStorage` (`"AppleEffaceableStorage not immediately available; retrying..."`) y un flag `no-effaceable-storage` con su propio log explícito si está activo. Trap-on-overflow: `EncryptedBlockStorage`=3, `apfs`=10, más alto, consistente con ser un filesystem completo que parsea estructuras en disco. Sin hallazgo de vulnerabilidad en ninguno de los dos: arquitectura general confirmada, no auditoría exhaustiva función por función dado el tamaño de `apfs.kext`.

**Cómo funciona internamente:** estos dos kexts completan, en capas distintas, la cadena de cifrado de almacenamiento en reposo. `EncryptedBlockStorage` es la capa de bloque: sus clases centrales (`EncryptingBlockStorageDevice`, `EncryptedMediaFilter`, `EffacingMediaFilter`, cada una con su `UserClient`) interceptan el I/O de disco y lo cifran/descifran de forma transparente, consumiendo `IOAESAccelerator` como motor y comprobando explícitamente un "nivel de confianza del sistema" antes de descifrar la clave de medio.

`apfs.kext` es el filesystem real que vive encima de esa capa de bloque: sus 8 clases (`AppleAPFSContainer`/`Volume`/`UserClient`/`BSDClient`/`Media`/etc.) no gestionan las claves de cifrado por sí mismas, sino que delegan el envoltorio de la clave de medio al AKS (Apple Key Store)/SEP (strings `sep_wrapped`, `unwrap_media_key_from_class`). Es decir, el filesystem confía en una capa externa para la gestión de claves, y solo opera sobre los datos ya desenvueltos.

En el sistema más amplio, esto cierra junto con `IOCryptoAcceleratorFamily` ([§3.21](sec3-025-3-21-iocryptoacceleratorfamily-aceleracion-criptografica-por-hardware-.md), el motor) y `AppleEffaceableStorage` ([§3.24](sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md), el borrado criptográfico de claves) la cadena completa: filesystem (`apfs`) → capa de bloque cifrado (`EncryptedBlockStorage`) → motor de cifrado (`IOAESAccelerator`) → gestión de claves (AKS/SEP) → borrado (`AppleEffaceableStorage`).
