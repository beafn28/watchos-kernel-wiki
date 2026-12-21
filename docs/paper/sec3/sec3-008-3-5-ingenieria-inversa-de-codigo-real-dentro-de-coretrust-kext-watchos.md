### 3.5 Ingeniería inversa de código real: dentro de `CoreTrust.kext` (watchOS 5.0, 16R364)

Todo lo anterior ([§3.1](sec3-004-3-1-componentes-anadidos-de-seguridad-directa.md)-3.4) es análisis de **metadatos** (catálogo de kexts, tamaños, strings globales). Esta sección es distinta: es desensamblado real de instrucciones ARM Thumb-2, método documentado paso a paso para que sea reproducible.

**Método:**
1. Del plist `_PrelinkInfoDictionary` se extrae la entrada de `com.apple.kext.CoreTrust`: `_PrelinkExecutableLoadAddr = 0x80612000`, `_PrelinkExecutableSize = 0x6000`.
2. Esa dirección virtual se traduce a offset de fichero usando el rango del segmento `__PRELINK_TEXT` del kernelcache completo (`addr 0x080580000-0x081577000`, `off 0x0052f000-0x01526000`): `file_offset = 0x0052f000 + (0x80612000 - 0x80580000) = 0x5c1000`.
3. Se vuelcan `0x6000` bytes con `dd` desde ese offset. El resultado **no es código suelto**: empieza con `feedface` (`MH_MAGIC`, 32-bit): cada kext prelinked lleva embebido su propio Mach-O completo (`KEXTBUNDLE`, `CPU=ARM v7k`), con sus propios load commands y secciones.
4. Al ser un Mach-O válido, se desensambla directamente con `otool -tv` (herramienta nativa de macOS, sin necesidad de Xcode completo) para `__TEXT,__text`, y con `capstone` (`CS_ARCH_ARM`/`CS_MODE_THUMB`) para `__TEXT,__stub`, que `otool -tv` no cubre.

**Hallazgo 1: paths de build internos sin limpiar, en texto plano en `__cstring`:**

```
/BuildRoot/Library/Caches/com.apple.xbs/Sources/CoreTrust/CoreTrust-20.200.5/Source/CMS.c:194
/BuildRoot/Library/Caches/com.apple.xbs/Sources/CoreTrust/CoreTrust-20.200.5/Source/X509Chain.c:112
```

Confirma, con evidencia de código fuente (no solo el nombre del kext), que CoreTrust implementa parsing **CMS** (Cryptographic Message Syntax, el formato real de las firmas de código de Apple) y validación de **cadena X.509**, y fija el número de versión interno exacto del componente (`CoreTrust-20.200.5`) para esta build.

**Hallazgo 2: dos strings sin explicación pública, en el mismo bloque de cadenas que los paths anteriores:**

```
"Savage - Factory"
"Yonkers - Factory"
```

No se ha podido confirmar su significado (no hay writeup público que los mencione; podrían ser nombres de configuración de fábrica/certificado, no necesariamente codenames de hardware; esto se deja explícitamente como pregunta abierta, no como afirmación).

**Hallazgo 3: las CAs contra las que valida la cadena, también en claro:**

```
Apple iPhone Certification Authority
Apple Code Signing Certification Authority
```

**Hallazgo 4: mecánica de los stubs de llamada externa (tabla de `bl` más frecuentes en las 4413 líneas de desensamblado de `__text`):**

| Dirección destino | Nº de llamadas | Sección |
|---|---|---|
| `0x80615580` | 82 | `__stub` |
| `0x806156a0` | 37 | `__stub` |
| `0x80613f94` | 22 | función interna del propio kext |
| `0x80615540` | 17 | `__stub` |

El stub en `0x80615580` (el más llamado, 82 veces) es un trampolín PC-relativo clásico (`movw`/`movt ip,#0` / `add ip,pc` / `ldr.w ip,[ip]` / `bx ip`) que carga un puntero desde `__DATA,__nl_symbol_ptr` (offset de fichero `16400`). Ese puntero resuelve a **`0x805d543d`** (bit bajo activo ⇒ función Thumb en `0x805d543c`).

**Resuelto de forma automática y confirmado, no es ya una hipótesis:** se escribió un segundo script (`tool/resolve_stubs.py`) que reproduce el parseo de Mach-O 32-bit a mano (sin depender de `otool`) y resuelve los **26 stubs** de `__TEXT,__stub` uno por uno con `capstone`. Cruzando cada dirección resuelta contra el mapa de direcciones de todos los kexts (`_PrelinkExecutableLoadAddr`/`_PrelinkExecutableSize` de los 158 kexts del mismo build), se confirma que **5 de los stubs más llamados (incluido el de 82 llamadas) caen dentro del rango de direcciones de `com.apple.kec.corecrypto`** (`0x805d5000`–`0x805daxxx` aprox., dentro de su rango declarado). Es decir: CoreTrust llama repetidamente a primitivas de `corecrypto` para parsing/crypto, confirmado por dirección, no por nombre de dependencia declarada.

Otros 4 stubs resueltos (`0x800ea7e9`, `0x80009973`, `0x80009150`, `0x8002d0bb`) caen en un rango de direcciones **mucho más bajo** (`0x8000xxxx`-`0x800exxxx`), fuera de `__PRELINK_TEXT`, es decir, en el propio `__TEXT` del kernel XNU base, consistente con llamadas directas a KPIs del kernel (`com.apple.kpi.libkern`/`com.apple.kpi.bsd`, declaradas también en `OSBundleLibraries` de CoreTrust). Detalle curioso: `0x80009150` resuelve con el bit de Thumb **desactivado**: es una función en modo ARM de 32 bits en un kernelcache que es, por lo demás, enteramente Thumb-2; no se pudo identificar su propósito exacto sin símbolos, pero es inusual y queda anotado como punto a investigar.

**Hallazgo 5: patrón de "fail-fast" ante overflow, confirmado en código, no supuesto:**

Cada chequeo de límites en la función de entrada sigue el mismo patrón: `adds r0, r3, r1` (suma puntero+longitud) → `cmp r0, r3` (¿el resultado es menor que el operando? ⇒ hubo wraparound) → `blo.w 0x80612e36`. Se desensambló el destino de ese salto: es una instrucción **`trap`** (Thumb `UDF`, aborta el proceso). Es decir: ante cualquier señal de overflow aritmético al sumar puntero+longitud durante el parsing CMS/X.509, CoreTrust no intenta "manejar" el error: **aborta inmediatamente**. Es el patrón defensivo correcto para este tipo de código (parsers de formatos binarios no confiables como certificados), y confirma en código una precaución que en el pasado ha sido justo la clase de bug explotado en otros parsers de certificados de Apple; un contraste relevante.

**Hallazgo 6: helper interno de copia con verificación (`0x80612e4c`, llamado 6 veces desde la función de entrada):**

Toma 4 argumentos (puntero origen, longitud, un tercer puntero, y un cuarto valor leído del stack del llamador), resuelve una dirección vía el mismo patrón `movw`/`movt`/`add pc` (típico de acceso a constantes `__DATA` relativas a posición), y delega en otro stub externo (`0x80615570`) comprobando el valor de retorno con `cbz` antes de continuar. El patrón completo (longitud+puntero validados antes de llamar, retorno comprobado con `cbz` inmediatamente después) es consistente con un wrapper interno de "copia seguro" usado repetidamente por el parser CMS. No se pudo confirmar el nombre real de la función sin tabla de símbolos, así que se reporta como patrón observado, no como hecho nombrado.

**Hallazgo 7: claves públicas RSA pineadas directamente, sin certificado, en `__TEXT,__const`:** a diferencia de `AppleImage4` ([§3.8](sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md), certificados X.509 completos), los 3 blobs ASN.1 encontrados en el `__const` de CoreTrust son `SubjectPublicKeyInfo` puros (`SEQUENCE{SEQUENCE{OID rsaEncryption, NULL}, BIT STRING}`), es decir, claves públicas ancladas directamente, sin envoltorio de certificado. Extraídas y confirmadas con `openssl pkey -pubin`: dos de 2048 bits y una de 4096 bits, todas RSA. Esto es coherente con el propósito declarado de CoreTrust (validación de firma de código independiente de la cadena de confianza X.509 normal) y con investigación pública ya existente sobre CoreTrust en iOS, donde el mecanismo de anclaje de clave fija (no de cadena de certificados) ha sido el punto de interés en vulnerabilidades reportadas. Aquí se confirma que el mismo diseño de anclaje por clave pinneada, sin cadena, está presente también en el firmware de watchOS.

**Por qué esto es distinto a todo lo anterior en el paper:** es la primera sección que muestra código máquina real, no catálogos derivados. Es parcial (función de entrada + un helper interno + mapeo de stubs, no el binario completo) pero reproducible por cualquiera con las mismas herramientas públicas (`ipsw`, `otool`, `capstone`) sobre el mismo firmware con el hash verificado en §1.

**Hallazgo 8: decompilación completa con Ghidra (las 54 funciones del binario) y comparación con investigación pública ya existente sobre CoreTrust:** tras instalar Ghidra 11.4.2 (headless, vía Homebrew) se importó el binario completo y se decompilaron sus 54 funciones (ninguna dio error de desensamblado). La función más grande (`0x80614054`, 2632 bytes) resultó ser, sin ambigüedad, **un parser ASN.1/DER manual** que usa repetidamente el stub de `corecrypto` más llamado de todo el binario (el de 82 llamadas identificado en el Hallazgo 4) con distintos tags DER como primer argumento (`2`, `6`, `0xa0000000`, etc., consistentes con `INTEGER`, `OBJECT IDENTIFIER` y un tag de contexto explícito `[0]`), seguido de comparaciones de OID contra constantes (`thunk_EXT_FUN_800ea7e8`, usado como lo que parece una rutina de comparación de bytes tipo `memcmp`) para decidir entre ramas de distinto algoritmo. El patrón completo coincide con el parsing manual de una estructura CMS `SignedData` (RFC 5652) campo a campo.

**Comparación con fuentes públicas (búsqueda realizada antes de afirmar nada, no se asume prioridad):** existe investigación pública sobre CoreTrust: [Dynastic Research, "CoreTrust: an overview" (2019)](https://research.dynastic.co/2019/01/31/coretrust-overview) y unas notas de reversing publicadas como gist por zhuowei ([`more_coretrust_notes.txt`](https://gist.github.com/zhuowei/5ba1d226effcb89dabb170e85c1455e3), fechadas octubre de 2023) nombran funciones reales como `CTEvaluateAMFICodeSignatureCMS`, `X509CertificateParseImplicit`, `validateSignerInfo` y `X509ChainCheckPathWithOptions`, y documentan offsets de struct para una `ContentInfoSignedData` (tamaño `0x78`, con `signerInfo`@`0x38`, `signerInfoCount`@`0x40`) y una `SignerInfo` (tamaño `0x90`).

**Comprobación honesta, no asumida:** la función `0x80614054` aquí analizada hace un `memset` inicial de **`0xa8` bytes (168)** y escribe campos hasta el offset `+0x88`. No coincide exactamente con ninguno de los dos tamaños de struct documentados en el gist.

Esto no es una contradicción. El gist documenta notas de octubre de 2023, muy probablemente sobre una versión de iOS/macOS actual, mientras que este análisis es sobre **CoreTrust-20.200.5, compilado en 2018 para watchOS** (versión interna confirmada en el Hallazgo 1). Es coherente, y de hecho interesante, que el layout del struct interno haya cambiado en 5 años de evolución del código.

No se afirma que `0x80614054` sea exactamente `X509CertificateParseImplicit` sin una correspondencia byte a byte confirmada. Se reporta como comportamiento altamente consistente con parsing manual de `SignedData` vía primitivas DER de `corecrypto`, con un struct de versión distinta a la documentada públicamente: dato nuevo que ninguna de las dos fuentes encontradas cubre, ya que ninguna menciona watchOS.

**Dato de contexto adicional verificado en la misma búsqueda:** el "fail-fast"/trap-on-overflow documentado en el Hallazgo 5 de esta sección ahora tiene nombre real: Ghidra identificó la instrucción de abort como la pseudo-función `software_udf(codigo, direccion)`, confirmando por el propio desensamblador (no solo por el opcode crudo) que es un fallo de instrucción indefinida disparado por software, consistente con el patrón ya documentado.

**Hallazgo 9: dos OIDs de Apple no documentados públicamente, extraídos y decodificados de la segunda función más grande del binario (`0x80613204`, 1938 bytes):** esta función recorre en bucle las extensiones X.509 del certificado (`SEQUENCE OF Extension`), extrayendo el OID de cada una (longitud exactamente 9 bytes) y comparándolo contra 5 constantes hardcodeadas vía el mismo comparador tipo `memcmp` ya identificado (`thunk_EXT_FUN_800ea7e8`).

Se resolvieron a mano las direcciones reales de esas constantes (mismo método de [§3.5](sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md): `ldr [pc,#imm]` + `add pc`, verificado instrucción a instrucción porque Ghidra calculó mal la aritmética PIC aquí igual que en otros puntos de este trabajo) y se decodificaron los bytes DER como object identifier. Dos de los cinco se decodificaron limpiamente:

- `1.2.840.113635.100.9.1`
- `1.2.840.113635.100.9.2`

Ambos caen bajo el arco de empresa de Apple (`1.2.840.113635` = Apple Inc., registrado en IANA PEN), dentro de la rama `appleDataSecurity (100)`.

**Verificado con búsqueda antes de afirmar novedad:** los registros públicos de OID consultados (oid-base.com) listan para `appleDataSecurity(100)` los hijos `1` (appleTrustPolicy), `2` (appleSecurityAlgorithm), `3` (appleDotMacCertificate), `4` (appleExtendedKeyUsage), `5` (appleCertificatePolicies), `6` (appleCertificateExtensions) y `13`-`15`. El arco `9` no aparece en ningún registro público consultado. Esto parece ser un OID de extensión interno de Apple sin documentar públicamente, usado por CoreTrust para reconocer/clasificar algún tipo concreto de certificado, probablemente relacionado con el "marcador de tipo de certificado" que Dynastic Research describe de forma genérica sin dar el OID exacto (ver Hallazgo 8).

No se pudo determinar el significado semántico exacto de `.9.1` frente a `.9.2` sin más contexto. Los otros 3 OIDs comparados en la misma función no se lograron decodificar limpiamente por un desajuste de alineación de bytes no resuelto, y se reporta esa limitación en vez de forzar un resultado.

**Cómo funciona internamente:** el rol de `CoreTrust` es validar la firma de código, estructura CMS/X.509 real confirmada por los paths de build en `__cstring`, de forma *independiente* de la cadena de confianza X.509 normal del sistema. Ancla la verificación a 3 claves públicas RSA (dos de 2048 bits, una de 4096) pinneadas directamente en `__TEXT,__const`, no a certificados emitidos dinámicamente: comprometer una CA intermedia no basta para falsificar una firma que este kext acepte.

Internamente el flujo es el siguiente: una función de entrada detecta overflow aritmético con el patrón "trap-on-overflow" (`software_udf`) antes de cualquier operación de puntero+longitud. Un orquestador CMS (`FUN_80613ab0`) coordina en secuencia el parseo del `SignedData`/`CertificateSet` (bucle sobre certificados vía `FUN_80614054`, stride de 168 bytes) y el bucle de `SignerInfo` (`FUN_80612f08`), que invoca un callback de validación por cada firmante, hasta una verificación de cadena final. Un dispatcher de algoritmo de firma (`FUN_80614e3c`) reconoce 6 OIDs públicos estándar y permite tanto RSA como ECDSA.

No hay gestión de memoria dinámica (`malloc`/`free`) en ningún punto: todo el pipeline opera sobre buffers de pila fijos, coherente con el patrón trap-on-overflow como única defensa real. Para las primitivas criptográficas de bajo nivel (hash, operaciones DER) delega, confirmado por dirección de llamada y no por nombre declarado, en `com.apple.kec.corecrypto`. Quién lo llama no se confirmó en este análisis, ya que el consumidor de la validación CMS vive fuera de este binario, pero por diseño es la pieza que el sistema de validación de firma de código del kernel consulta para decidir si un binario firmado es de confianza, en paralelo con la jerarquía X.509 estándar que valida `AppleImage4` para manifiestos de firmware ([§3.6](sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md)).
