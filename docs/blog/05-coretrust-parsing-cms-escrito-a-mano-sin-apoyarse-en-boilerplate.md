## `CoreTrust`: parser CMS/X.509

*El detalle técnico completo de este capítulo está en [§3.5 del whitepaper](../paper/sec3/sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md).*

Primera cosa que confirma el propio binario: CoreTrust no tiene sección `__mod_init_func`. No es una clase C++/IOKit: es código de kernel en C plano, sin registro en el sistema de metaclases. Es la primera asimetría arquitectónica real frente a `AppleImage4`, que sí lo es, y vuelve más adelante.

### la función de entrada y el patrón que se repite nueve veces

La función de entrada de CoreTrust (dirección `0x80612990`) hace lo que cabría esperar de un parser ASN.1 escrito a mano: trae bytes, llama repetidamente al stub externo más usado de todo el binario (82 veces solo dentro de esta función), pasándole un tag DER distinto cada vez como primer argumento. Resolví ese stub con un script que parsea el Mach-O 32-bit a mano (no depende de `otool`) y resuelve los 26 trampolines PC-relativos de `__TEXT,__stub` uno por uno con `capstone`: el destino cae dentro del rango de direcciones de `com.apple.kec.corecrypto`. Es decir, CoreTrust delega el parseo de bajo nivel de ASN.1/DER en `corecrypto`, no lo reimplementa.

Cada chequeo de límites en esa función sigue exactamente el mismo esqueleto:

```asm
adds r0, r3, r1      ; suma puntero + longitud
cmp  r0, r3          ; si el resultado es MENOR que un operando, hubo overflow
blo.w 0x80612e36     ; salta si hubo overflow
```

y en `0x80612e36` hay, literalmente, una instrucción `trap` (Thumb `UDF`). No un manejador de error, no un código de retorno: un abort inmediato de instrucción indefinida. Decompilado con Ghidra, el decompilador nombra esa instrucción como la pseudo-función `software_udf(codigo, direccion)`, confirmación independiente, por el propio desensamblador y no solo por el opcode crudo en bruto, de que es exactamente eso.

Este patrón aparece **nueve veces** solo dentro de CoreTrust, revisado función por función hasta cubrir las 54 que tiene el binario (26 de ellas son trampolines triviales de 16 bytes, ya catalogados; de las 28 funciones con lógica real, prácticamente todas las que tocan bytes de entrada no confiable llevan este chequeo). Sumado a las 27 que tiene `AppleImage4`, da 36 sitios de fail-fast entre los dos kexts. Con solo estos dos kexts no puedo decir que sea "el estilo de Apple" en general (eso sería generalizar de dos casos a todo un ecosistema), pero sí puedo decir que no es casualidad dentro de estos dos: es un patrón consistente, repetido docenas de veces, compartido por dos binarios compilados y enlazados por separado.

### el prólogo y el canary, instrucción a instrucción

El prólogo de la función de entrada reserva un marco de pila de 128 bytes reales:

```asm
80612990  push   {r4, r5, r6, r7, lr}
80612992  add    r7, sp, #0xc
80612994  push.w {r8, r10, r11}
80612998  sub    sp, #0x60
8061299a  mov    r3, r0
```

El primer `push` mete cinco registros (20 bytes) y fija `r7` como frame pointer apuntando a `sp+0xc`: el ajuste estándar de Thumb-2 para que `r7` quede justo sobre el slot de `lr` guardado. El segundo `push.w` es una instrucción de 32 bits, no de 16, porque incluye `r8` y `r10`, fuera del rango de 3 bits que permite el `push` corto. `sub sp,#0x60` reserva 96 bytes de locales. `r3` recibe el puntero de entrada que se va a parsear.

El canary se resuelve con doble indirección, no una:

```asm
8061299c  movw   r0, #0x3702
806129a0  movt   r0, #0x0
806129a4  mov    r8, r2
806129a6  add    r0, pc          ; r0 = 0x3702 + (pc+4) = 0x806160ac
806129a8  ldr    r0, [r0]        ; primer nivel: GOT -> puntero real
806129aa  ldr    r0, [r0]        ; segundo nivel: deref -> valor del canary
806129ac  str    r0, [sp, #0x5c] ; se guarda en el ultimo slot del frame
```

`0x806160ac` es la misma dirección global que usa, de forma completamente independiente, el parser grande `FUN_80614054` para su propio canary: confirma que es un slot único de `___stack_chk_guard`, no una variable local a cada función. Se lee dos veces porque `r0` primero apunta al slot GOT (porque esto es código PIE) y después se desreferencia para sacar el valor real.

### un tag que no es un puntero, y lo que revela

```asm
806129b6  ldr    r5, [pc, #0x388]   ; literal: 0x20000010
806129b8  add.w  r10, r3, r1        ; r10 = fin del buffer de entrada, ya validado
806129bc  movs   r0, #0x0
806129be  add    r1, sp, #0x40
806129c0  sub.w  r2, r7, #0x31
806129c4  strb   r0, [r7, #-49]     ; flag local a 0
806129c8  strb   r0, [r7, #-50]     ; segundo flag local a 0
806129cc  mov    r0, r5
806129ce  str.w  r10, [sp]
806129d2  bl     0x80612e4c
```

El literal `0x20000010` no es una dirección: es un valor directo que se pasa como primer argumento al helper ya documentado. En notación de tag ASN.1/BER, `0x20` es el bit "constructed"; el patrón completo es el mismo tipo de constante de tag-con-clase-contextual que reaparece más abajo como `0xa0000000` (constructed + contexto 0, el campo `version` `[0]` explícito de un `TBSCertificate`). Dos campos de 1 byte se ponen a cero justo antes: banderas de estado que el resto de la función va marcando según avanza el parsing.

A partir de aquí se repite, campo tras campo del certificado, el mismo esqueleto: extraer con el tag correcto, comprobar overflow, comparar si aplica, seguir. Una muestra de ese patrón ya aplicado a un `OBJECT IDENTIFIER` real:

```asm
806129e4  adds   r4, r2, r0
806129e6  add    r1, sp, #0x40
806129e8  movs   r0, #0x6         ; tag DER = 6 -> OBJECT IDENTIFIER
806129ea  mov    r3, r4
806129ec  bl     0x80615580       ; stub de corecrypto, el mas llamado de toda la funcion
```

`r0=0x6` es el tag DER estándar para `OBJECT IDENTIFIER`: este tramo está extrayendo un OID, justo antes de compararlo contra una constante resuelta por PIC usando el comparador raíz `0x80613fb0` (longitud primero, luego `memcmp`). Y más adelante, el tag de contexto `0xa0000000` marca con precisión dónde entra el parsing en el cuerpo del `TBSCertificate` propiamente dicho: justo en su campo `version`, el primero según RFC 5280.

El resto de la función, hasta el final, sigue la misma estructura de bloques, pero terminé de trazarlo y hay una corrección real que hacer sobre algo que había dado por asumido. El parser grande (`FUN_80614054`, el de los 2632 bytes y el `memset` de 168 bytes) no parsea "el" certificado. Se llama **dentro de un bucle**:

```asm
80612cb4  mov.w ip, #0xa8          ; 168 — el MISMO tamaño del memset de FUN_80614054
80612cbc  mul   r0, r2, ip         ; indice * stride
80612cc0  smmul r1, r2, ip         ; mismo patron de deteccion de overflow ya visto en AppleImage4
80612cc4  mla   r2, r2, ip, r3
80612cc8  cmp.w r1, r0, asr #31
80612cd6  blo.w #0x80612e36        ; trap
80612cdc  bne.w #0x80612e36        ; trap
...
80612d6c  mov  r0, r3
80612d6e  mov  r1, sb
80612d70  bl   #0x80614054         ; UNA LLAMADA POR ITERACION del bucle
```

El stride (168 bytes) coincide exacto con lo que `FUN_80614054` reserva al entrar. No es coincidencia: la función de entrada reserva un slot de 168 bytes por cada certificado de un **conjunto**, y `FUN_80614054` parsea uno de ellos por invocación: el campo `certificates [0] IMPLICIT CertificateSet OPTIONAL` del `SignedData` de CMS (RFC 5652), no el `TBSCertificate` aislado que había asumido al documentarlo la primera vez. Lo corrijo aquí en vez de dejar la primera lectura como estaba.

Interesante además: el mismo patrón de detección de overflow en una multiplicación (`smmul` + comparación de signo) que encontré por primera vez en el bucle de propiedades de `AppleImage4` reaparece aquí, en CoreTrust, protegiendo un cálculo de índice completamente distinto. No es un patrón de un kext: es un patrón del compilador o de una guía de estilo interna compartida entre ambos.

### tres claves pineadas, sin certificado alrededor

En `__TEXT,__const` de CoreTrust hay tres blobs ASN.1 que parecían certificados a primera vista y no lo son. Son `SubjectPublicKeyInfo` puros (`SEQUENCE{SEQUENCE{OID rsaEncryption, NULL}, BIT STRING}`), sin el envoltorio de certificado X.509 completo alrededor:

```
$ openssl pkey -pubin -inform DER -in ct_cand_1a0.der -noout -text | head -2
Public-Key: (2048 bit)
$ openssl pkey -pubin -inform DER -in ct_cand_2c6.der -noout -text | head -2
Public-Key: (4096 bit)
$ openssl pkey -pubin -inform DER -in ct_cand_564.der -noout -text | head -2
Public-Key: (2048 bit)
```

Dos de 2048 bits, una de 4096, todas RSA. Esto es coherente con el propósito declarado de CoreTrust (validación de firma de código independiente de la cadena de confianza X.509 normal del sistema) y con investigación pública ya existente sobre CoreTrust en iOS, donde el anclaje por clave fija (no por cadena de certificados) ha sido precisamente el punto de interés en vulnerabilidades reportadas anteriormente. Aquí queda confirmado que el mismo diseño de anclaje está presente también en firmware de watchOS de 2018.

### dos OIDs que no aparecen en ningún registro público

La función que parsea las extensiones X.509 del certificado (`0x80613204`, 1938 bytes) recorre en bucle la `SEQUENCE OF Extension`, extrae el OID de cada una y lo compara contra cinco constantes usando el mismo comparador tipo `memcmp` ya identificado (`thunk_EXT_FUN_800ea7e8`). Resolví las direcciones reales de esas constantes a mano (mismo patrón `ldr[pc,#imm]` + `add pc` usado en el resto del análisis) y decodifiqué los bytes DER como object identifier. Dos de los cinco salieron limpios:

```
1.2.840.113635.100.9.1
1.2.840.113635.100.9.2
```

`1.2.840.113635` es el arco de empresa registrado de Apple ante IANA. Antes de afirmar que esto es novedoso, lo comprobé: los registros públicos de OID que consulté (oid-base.com) documentan, dentro de `appleDataSecurity(100)`, los hijos del 1 al 6 y del 13 al 15 (`appleTrustPolicy`, `appleSecurityAlgorithm`, `appleDotMacCertificate`, `appleExtendedKeyUsage`, `appleCertificatePolicies`, `appleCertificateExtensions`, y algunos más arriba). El arco **9** no aparece en ninguno de esos registros. Es, con alta probabilidad, un marcador interno de clasificación de certificado que Apple nunca publicó formalmente.

Terminé de resolver los otros tres OIDs comparados en la misma función, probando varios desplazamientos de byte hasta encontrar una decodificación válida. El resultado fue más simple de lo que esperaba: no son tres OIDs nuevos, son **re-comprobaciones de los mismos dos** (`.9.1` y `.9.2` aparecen cada uno dos veces, en ramas de código distintas, consistente con validar la misma extensión en dos puntos de control separados del parsing, no un error de desensamblado). El quinto es un OID distinto, y este sí es público: `1.2.840.113549.1.9.5`, `signingTime`, un atributo estándar de PKCS#9 (RFC 2985) que indica la hora de firma dentro de un `SignerInfo` de CMS. De los cinco, solo dos son realmente sin documentar; el resto se explica sin necesidad de inventar nada.

### el dispatcher de algoritmo de firma: seis OIDs, estos sí estándar

Otra función (`0x80614e3c`) resuelve qué algoritmo de firma usar comparando el OID de `signatureAlgorithm` extraído del `SignerInfo` contra seis constantes. El primer intento de resolver esta indirección falló: calculé mal la dirección de la instrucción `add` en el patrón PIC y me dieron bytes corruptos que descarté explícitamente en vez de forzar un OID inventado. El segundo intento, con el cálculo corregido, dio seis OIDs limpios, sin ambigüedad, y estos sí son públicos (RFC 3279 y RFC 8017):

```
1.2.840.113549.1.1.5     sha1WithRSAEncryption
1.2.840.113549.1.1.11    sha256WithRSAEncryption
1.2.840.113549.1.1.12    sha384WithRSAEncryption
1.2.840.10045.4.1        ecdsa-with-SHA1
1.2.840.10045.4.3.2      ecdsa-with-SHA256
1.2.840.10045.4.3.3      ecdsa-with-SHA384
```

Esto confirma algo que no sabía hasta este punto del análisis: CoreTrust soporta verificación de firmas ECDSA, no solo RSA. Hasta entonces solo había encontrado claves RSA pineadas en `__const`: no hay indicio todavía de dónde viven las claves EC equivalentes, si las hay embebidas de la misma forma.

### el resto del pipeline, pieza por pieza

El barrido final sobre las 54 funciones de CoreTrust (ninguna quedó sin leer) encontró el resto de la cadena:

- `FUN_80612f08` (580 bytes) es el bucle real que itera sobre el array de `SignerInfo` de la estructura CMS, parseando cada entrada con tags DER anidados, calculando un digest y, esto es lo interesante, invocando por cada entrada válida un **callback recibido como parámetro**, no una función hardcodeada. Coincide estructuralmente con el flujo que describe la investigación pública existente sobre CoreTrust (`CTParseSignerInfos` llamando a un callback de validación por cada `SignerInfo`), aunque no puedo confirmar el nombre real de la función sin símbolos.
- `FUN_806139e0` (204 bytes) es el decodificador de longitud BER, y aquí hay un dato que no esperaba: maneja explícitamente el byte `0x80` (longitud indefinida, válida en BER pero no en DER estricto), con un flag de salida distinto al de las formas largas normales. CoreTrust no asume que toda su entrada sea DER estricto.
- `FUN_8061314c` (182 bytes) es el primitivo recursivo de más bajo nivel, tag+longitud combinados, con soporte de "cualquier tag" opcional.
- `FUN_80613ab0` (316 bytes) es, por forma, el orquestador de todo el pipeline: llama en secuencia a la función de entrada, al bucle de `SignerInfo`, y a la verificación de cadena. Es el punto que coordina el proceso completo de validación CMS de principio a fin.
- `FUN_80615244` (406 bytes) recorre la lista enlazada de certificados ya mencionada (campos `+0x94` para el recorrido, `+0x9c` como valor por nodo, confirmado por `FUN_8061512c`), leyendo los mismos offsets de struct que usa el parser grande.
- `FUN_806153f4`/`FUN_8061546c` comparan OIDs reconocidos y hacen operaciones a nivel de bit sobre un campo de flags, consistente con la asignación de `policy_flags` por CA raíz reconocida que describe la investigación pública ya citada (de nuevo, sin poder confirmar el nombre exacto de la función).
- No encontré, en ningún punto del binario, `malloc`/`free` dinámico ni primitivas de lock. Todo el pipeline CMS opera sobre buffers de pila de tamaño fijo: consistente con código de kernel que evita asignación dinámica en la ruta de validación de firma, una decisión de diseño razonable para este tipo de código.

### comparando con lo que ya está publicado

Existe investigación previa real sobre CoreTrust: [Dynastic Research, "CoreTrust: an overview" (2019)](https://research.dynastic.co/2019/01/31/coretrust-overview), y unas notas informales de reversing publicadas como gist por zhuowei en 2023 (`more_coretrust_notes.txt`) que nombran funciones reales como `validateSignerInfo`, `X509CertificateParseImplicit`, `X509ChainCheckPathWithOptions`, y documentan offsets de struct para una `ContentInfoSignedData` (tamaño 0x78) y una `SignerInfo` (tamaño 0x90).

El parser más grande que encontré en este análisis (`0x80614054`, 2632 bytes) hace un `memset` inicial de 168 bytes y escribe campos hasta el offset `+0x88`: eso no coincide con ninguno de los dos tamaños documentados en el gist. No es un error de medición de mi parte: el gist documenta notas de octubre de 2023, casi con seguridad sobre una versión de iOS/macOS actual, mientras que este análisis es sobre CoreTrust compilado en 2018 para watchOS (versión interna confirmada por string: `CoreTrust-20.200.5`). Es, de hecho, interesante que el layout del struct interno haya cambiado en cinco años de evolución del código. No afirmo que mi función sea exactamente `X509CertificateParseImplicit` sin una correspondencia byte a byte que pueda defender: la reporto como comportamiento altamente consistente, sobre una versión de struct distinta a la documentada públicamente.

Si doy un paso atrás, lo que hace CoreTrust en el fondo es validar la firma de código *al margen* de la cadena de confianza X.509 normal del sistema. Por eso ancla la verificación directamente a esas tres claves RSA pineadas en `__const`, no a certificados emitidos dinámicamente: comprometer una CA intermedia no bastaría para que este kext acepte una firma falsa. Todo el pipeline que fui trazando encaja en un orquestador único (`FUN_80613ab0`) que llama en secuencia a la función de entrada, al bucle de `SignerInfo` y a la verificación de cadena, y no hay `malloc`/`free` en ningún punto: todo corre sobre buffers de pila fijos, coherente con que el único mecanismo de defensa real sea el trap-on-overflow que ya documenté. Para la criptografía de bajo nivel no reimplementa nada: delega, confirmado por dirección de llamada, en `corecrypto`. Quién lo invoca no lo vi desde este binario, pero por diseño es la pieza que el sistema de validación de firmas del kernel consulta en paralelo a la jerarquía X.509 estándar que valida AppleImage4 para manifiestos de firmware.
