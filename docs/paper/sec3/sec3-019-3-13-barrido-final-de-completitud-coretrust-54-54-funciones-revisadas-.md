### 3.13 Barrido final de completitud: CoreTrust (54/54 funciones revisadas) y búsqueda del dispatcher real de IOUserClient

**CoreTrust, 54 de 54 funciones ya revisadas (26 son thunks de 16 bytes ya catalogados).** De las 28 funciones reales, este barrido final aportó 5 hallazgos nuevos no triviales:

- **El bucle real que parsea los `SignerInfo`** (`FUN_80612f08`, 580 bytes): itera un array, parsea cada entrada con tags DER anidados, calcula un digest y, por cada entrada válida, invoca un **callback recibido como parámetro**: coincide estructuralmente con el flujo público ya citado (`CTParseSignerInfos` → callback de validación), sin poder confirmar el nombre por símbolo.

![la función real que consume el certificado embebido, con el callback de validación recibido como parámetro](../../assets/img/ghidra_real_cert_consumer.png)
- **El decodificador BER de longitud maneja longitud indefinida** (`FUN_806139e0`, 204 bytes): además de las formas largas DER estándar, reconoce explícitamente el byte `0x80` (longitud indefinida, válida en BER pero no en DER estricto) con un flag de salida distinto. CoreTrust no asume DER estricto en toda su entrada: dato nuevo, no documentado antes.
- **El primitivo tag+longitud de más bajo nivel** (`FUN_8061314c`, 182 bytes), recursivo, con soporte de "cualquier tag" opcional.
- **El orquestador de más alto nivel** (`FUN_80613ab0`, 316 bytes): llama en secuencia a la función de entrada ya documentada, al bucle de `SignerInfo`, y a la función de verificación de cadena: por forma, es el punto que coordina todo el pipeline CMS de principio a fin.
- **Asignación de `policy_flags` por CA reconocida** (`FUN_806153f4`/`FUN_8061546c`): comparan OIDs extraídos contra constantes y hacen operaciones a nivel de bit sobre un campo de flags, consistente con la política por certificado raíz descrita en la investigación pública ya citada (Dynastic Research), sin poder confirmar el nombre exacto.
- **Sin gestión de memoria dinámica**: no se encontró `malloc`/`free` ni primitivas de lock en ningún punto: todo el pipeline CMS opera sobre buffers de pila fijos.
- **Corrección de una cifra propia:** el recuento de sitios `software_udf` (trap) solo dentro de CoreTrust es **9**, no una fracción de los "7 combinados" mencionados antes de este barrido: la cifra correcta combinada entre ambos kexts se actualiza a **36** (9 de CoreTrust + 27 ya confirmados de AppleImage4 en [§3.11](sec3-016-3-11-decompilacion-exhaustiva-de-las-181-appleimage4-54-coretrust-func.md)).

**AppleImage4: candidato fuerte para la tabla de despacho de `IOUserClient`, encontrado al tercer intento, por una vía incidental.** Los dos primeros intentos (array de structs de 5 campos con enteros pequeños 0-8; switch grande sobre selector) fallaron. Un tercer intento, buscando directamente el puntero crudo de `FUN_80dff490` (el candidato a `copyProperty` ya documentado) en todo el binario, encontró **una sola ocurrencia**, en `__DATA,__const`, dirección `0x80e061d8`, dentro de un bloque de memoria con esta forma:

```
0x80e061d0: 0x80dff365   (puntero a función)
0x80e061d4: 0x0
0x80e061d8: 0x80dff491   (FUN_80dff490, bit thumb)
0x80e061dc: 0x1
0x80e061e0: 0x0
0x80e061e4: 0x1
0x80e061e8: 0x100        (256 — coincide EXACTO con el límite de 256 bytes ya observado en el comportamiento de FUN_80dff490)
0x80e061ec: 0x80dff50d   (otro puntero a función)
0x80e061f0: 0x3
0x80e061f4: 0xffffffff   (sentinela de tamaño variable, consistente con kIOUCVariableStructureSize)
```

El patrón `{función, scalarIn, structIn, scalarOut, structOut}` coincide campo a campo con el struct público `IOExternalMethodDispatch`. Los dos intentos anteriores no lo encontraron porque asumían que los 4 campos enteros serían valores pequeños (0-8): aquí dos de los tres valores de contexto visibles (`0x100`, `0xffffffff`) están fuera de ese rango, y el filtro de búsqueda los descartaba.

**Cuarto intento: confirmado por xref directa, con código real que la usa como tabla de despacho.** Se encontró una única referencia en todo `__TEXT,__text`: `FUN_80dff404` (100 bytes) resuelve por PIC la dirección `0x80e061d8` y la usa así (desensamblado real verificado con `capstone`, resumido en los pasos que importan para el argumento: no reproduce línea por línea el chequeo de overflow adicional de la multiplicación, que también está presente pero no cambia la conclusión; el bounds-check real que de verdad gatea el selector es `cmp r1,#1; bls` al principio de la función, no el `cmp.w sb,#0x27; bhi` que aparece más abajo, redundante en esta ruta):

```asm
cmp   r1, #1                ; selector > 1 ?
bls   <sigue>                ; si r1 <= 1, continúa a la tabla
adds  r5, #0x21              ; si no, código de "selector inválido" directo
b     <retorno>               ; — y SALTA sin tocar la tabla ni el smmul de abajo
<sigue>:
movs  r3, #0x14              ; 20 = stride (5 campos x 4 bytes) = sizeof(IOExternalMethodDispatch)
smmul ip, r1, r3             ; overflow-check de r1*20 (mismo patrón visto en otras funciones), no el índice real
add.w r3, r1, r1, lsl #2     ; r3 = r1*5
lsl.w sb, r3, #2             ; sb = r3*4 = r1*20  (el índice real, calculado por shift+add, no por smmul)
add.w r3, r6, r3, lsl #2     ; entry_ptr = tabla_base + r1*20
cmp.w sb, #0x27              ; chequeo redundante en esta ruta: para llegar aquí ya se exigió r1<=1 arriba
bhi   <trap>                 ;   (sb=r1*20<=20<39 siempre) — código defensivo muerto en este camino concreto, no el gate real
ldr   r6, [r3]               ; primer campo: puntero a funcion
cbz   r6, <retorno simple>
ldr.w r6, [r5, #0x348]       ; llamada VIRTUAL en offset +0x348 de OTRO objeto, no llamada directa
blx   r6
```

Confirma, sin ambigüedad: la tabla de `0x80e061d0` se indexa de verdad como array de `IOExternalMethodDispatch` (stride de 20 bytes exacto, computado por shift+add, no por el `smmul`: ese `smmul` solo sirve para detectar overflow de la multiplicación, un chequeo redundante dado que `r1` ya está acotado a {0,1} por el `cmp r1,#1` inicial), y el código solo permite **2 selectores válidos** (0 y 1, por ese `cmp r1,#1` de entrada, no por el `cmp.w sb,#0x27` más abajo, que nunca llega a dispararse en esta ruta), no las 3 entradas que se habían catalogado: la tercera (`0x80e061ec`) nunca se indexa desde este punto. El dato no esperado: tras leer el puntero de la entrada, la función no lo llama directamente: hace una llamada **virtual** sobre un offset de vtable muy alto (`+0x348`, slot ~210) de un objeto distinto. Un offset de vtable tan grande es consistente con el patrón histórico de IOKit de reservar bloques grandes de slots sin usar en clases base para estabilidad de ABI.

**Decompiladas las dos funciones de la tabla: el selector 0 real es `FUN_80dff490`, confirmado recalculando con `capstone` la resolución PIC de `FUN_80dff404`** (`tabla_base` resuelve a `0x80e061d8`, y el primer campo de esa dirección, leído directamente, es `0x80dff491` = `FUN_80dff490`; una atribución a `FUN_80dff364` queda descartada, esa dirección ni siquiera es un punto de entrada de función real, cae en medio del cuerpo de otra función ya catalogada). **`FUN_80dff490` (selector 0) sí es un handler real de lectura de propiedad**: hace un cast de tipo (`thunk_EXT_FUN_803793e8`, el mismo `OSDynamicCast`-equivalente ya identificado en [§3.7.1](sec3-012-3-7-1-actualizacion-importante-ghidra-confirma-todo-el-analisis-manual.md)) sobre el objeto de entrada, obtiene la longitud de un `OSData` vía `thunk_EXT_FUN_80009268` (`getLength()`), y **si la longitud es menor que `0x100` (256, coincide exacto con el campo de contexto `0x100` ya documentado en la tabla), copia los bytes reales** vía `thunk_EXT_FUN_80008e28` (el `memcpy` ya confirmado en [§3.7.1](sec3-012-3-7-1-actualizacion-importante-ghidra-confirma-todo-el-analisis-manual.md)) al buffer de salida; si la longitud es mayor, devuelve un código de error sin copiar. Es, en efecto, un chequeo de tamaño real antes de la copia, no una ausencia de validación. `FUN_80dff50c` (selector 1) sigue siendo correcto tal y como se documentó: `ldr r0,[pc,#0]; bx lr`: `return constante_global;`, cero parámetros, cero lógica, confirmado por desensamblado directo. Ninguna de las dos funciones muestra falta de validación.

Esto cambia lo que se puede afirmar sobre la tabla: con el puntero de la entrada solo comprobado por `NULL` y pasado como dato (no invocado) a una llamada virtual sobre *otro* objeto distinto (`[r5,#0x348]`), las dos funciones de la tabla son, con alta probabilidad, **valores de capacidad o disponibilidad que ese tercer objeto consulta antes de decidir qué hacer**: no el código que procesa el argumento real de `externalMethod`. La ruta real userspace→parser de manifiestos IMG4, si pasa por esta clase, va a través del objeto virtual en `+0x348`, que sigue sin identificarse: el mismo límite ya documentado para la vtable `+0x88` de §3.7.2. La tabla de despacho existe y se usa de verdad (eso sigue confirmado), pero no es, por sí sola, la puerta de entrada completa a `externalMethod`.

**Se rastreó `r5` con precisión de instrucción.** No es una variable local ni un campo de contexto: es una dirección global fija (`0x80488f70`) resuelta por PIC desde un slot GOT (`0x80e05120`). Está fuera por completo del fichero `image4_50.bin`; comparada contra los rangos de segmento del kernelcache base, cae dentro del `__DATA` del kernel (`0x08047a000`-`0x080504000`), el mismo rango donde viven las dos superclases `OSMetaClass*` ya resueltas. No es una tercera clase C++ de este kext: es una referencia a un objeto o estructura global del kernel base.

Dato nuevo sobre el mecanismo: no hay un `ldr [r5]` previo para sacar el puntero a vtable antes de leer `[r5+0x348]`: el código indexa directamente ese offset sobre `r5`. Dos lecturas posibles, sin poder distinguirlas: `r5` ya es un puntero a vtable en sí mismo (llamada no-polimórfica a una clase base conocida en tiempo de compilación), o `r5` apunta a una estructura C con punteros a función en offsets fijos, no a un objeto C++ con vtable en el sentido habitual. Verificado que no hay ninguna otra referencia a `0x80488f70` ni a `0x80e05120` en todo el binario. Mismo límite que la vtable `+0x88` y las superclases: fuera de este archivo, sin símbolos, no se fuerza una identificación que la evidencia no sostiene.

**Lección metodológica sobre verificación cruzada contra el kernelcache completo.** El slot GOT (`0x80e05120`) se reverificó contra `extracted_63/.../kernelcache.release.Watch2,3`, y el valor no coincidía. La causa: `image4_50.bin` no pertenece al build 6.3, sino a watchOS 5.0 (build 16R364), confirmado comparando `_PrelinkExecutableLoadAddr` de `AppleImage4` en ambos plists (coincide exacto con `prelink_info_50.plist`, no con `prelink_info_63.plist`). Comparar un binario de un build contra el kernelcache de otro build distinto hace que cualquier dirección fija sea pura coincidencia, no evidencia de nada.

**Reverificado contra el kernelcache completo del build correcto (`extracted_50/16R364__Watch2,3/.../kernelcache.release.watch2`): el valor `0x80488f70` resuelve con `nm` a un símbolo real y coherente: `__ZTV12IOUserClient`, la vtable real de `IOUserClient`.** Esto confirma que `r5` es un puntero a la vtable de `IOUserClient` (o una clase que la hereda sin override en ese rango), consistente con una llamada no-polimórfica a una clase base conocida en tiempo de compilación, una de las dos lecturas que esta sección ya dejaba abiertas desde el principio, y reinstaura como correcta la lectura de [§3.7.2](sec3-013-3-7-2-intento-de-localizar-la-vtable-real-del-despacho-0x88-resultado-.md).

**Lección metodológica doble:** primero, cualquier valor leído de un slot GOT/`__nl_symbol_ptr` en un binario de kext aislado debe reverificarse contra el kernelcache completo antes de construir una narrativa sobre él. Segundo, antes de esa reverificación hay que confirmar que el kernelcache completo disponible pertenece al MISMO build que el binario aislado, no asumir que el único kernelcache ya extraído en el proyecto es automáticamente el correcto.

![el GOT slot real de `AppleImage4` (`0x80e05120`) resolviendo a `0x80488f70` = `__ZTV12IOUserClient`, confirmado contra el kernelcache del build correcto (5.0)](../../assets/img/ghidra_real_appleimage4_vtable_slot.png)

**Sobre la pregunta de `certificate-production-status` (tercer y último intento):** se escanearon las 0x4dec bytes completas de `__TEXT,__text` (no una función aislada) con `capstone`, buscando cualquier instrucción que resuelva las direcciones exactas de los dos descriptores (`certificate-production-status`@`0x80e05438`, `effective-production-status-ap`@`0x80e05798`) por los tres métodos PIC ya usados anteriormente. **Cero coincidencias.** No hay código en `AppleImage4` que cargue la dirección de esos dos descriptores directamente por literal, en ningún punto del binario, y eso sí está probado exhaustivamente sobre el binario completo, no es un límite de tiempo.

**Corrección necesaria, sin embargo, a la conclusión que se extraía de esto:** este método solo detecta acceso por dirección literal fija, y [§3.8](sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md) ya documentó que el recorrido dominante de la tabla de 19 propiedades es **genérico**: por índice calculado (`smmul` + stride), no por dirección literal de cada propiedad, con un segundo nivel de dispatch (`FUN_80dfedd4`) que decide el comportamiento según el *tipo declarado* (bool/uint32/etc.), no por nombre de propiedad. Si `certificate-production-status`/`effective-production-status-ap` se leen por ese camino genérico, lo más plausible para dos flags simples, este escaneo de direcciones literales nunca las habría encontrado, vivan donde vivan.

No se puede afirmar "vive fuera de este archivo": lo honesto es decir que, si la lógica vive aquí, vive en el mecanismo genérico ya descrito en [§3.8](sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md), y este método concreto de búsqueda no era el adecuado para localizarla ahí. La pregunta de producción-status sigue sin cerrar, con un límite de método más preciso del que se había declarado.
