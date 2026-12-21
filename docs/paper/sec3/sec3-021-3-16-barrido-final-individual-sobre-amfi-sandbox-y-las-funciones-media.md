### 3.16 Barrido final individual sobre AMFI, sandbox y las funciones medianas restantes de AppleImage4

#### AppleImage4: 13 funciones medianas revisadas, sin novedad estructural

13 funciones medianas (150-400 bytes), de las 24 funciones en ese rango de tamaño, las 13 que no estaban ya documentadas individualmente se leyeron una por una. Ninguna aporta un patrón de seguridad nuevo: todas reutilizan primitivas ya catalogadas (el lookup FourCC, el decodificador DER de bajo nivel, `corecrypto`, el patrón "valor directo vs. callback"). El dato que sí vale la pena anotar: `FUN_80dff656` y `FUN_80dff562` son **casi gemelas**, el mismo decodificador de tag+longitud DER de bajo nivel duplicado dos veces en el binario: el compilador generó dos instancias en vez de reutilizar una sola, consistente con inlining parcial o con dos unidades de compilación distintas enlazadas juntas, no con un error de análisis.

#### AMFI: catálogo de entitlements ampliado, cero trap-on-overflow confirmado

Se buscó el patrón de bytes exacto de la instrucción `UDF` en todo el binario. Aparecieron 2 coincidencias en `__text`, ambas verificadas por desensamblado de contexto y descartadas como relleno de alineación entre funciones, no alcanzable desde ningún flujo de control real. Confirma, no contradice, el hallazgo de §3.15.

**Catálogo de entitlements ampliado:** AMFI referencia directamente, además de los 2 ya documentados (`com.apple.private.amfi.can-load-trust-cache`/`can-check-trust-cache`), `com.apple.private.security.datavault.controller`, `com.apple.private.security.install`, `com.apple.private.signing-identifier` y `com.apple.private.skip-library-validation`. Ninguno pertenece al dominio de salud/sensores/Bluetooth del catálogo de 677 entitlements de [§6.1](../10-6-1-catalogo-de-entitlements-privados-relacionados-con-salud-sensores-bluetooth-.md): resultado negativo para esa hipótesis.

La función más grande de todo el binario (`FUN_806adebc`, 3114 bytes) se decompiló completa. No es un evaluador de políticas, como se había planteado antes: los campos de su único parámetro (puntero a buffer de entrada, cursor, contador de línea, pila auxiliar) son los de un contexto de lexer/parser, y el cuerpo tiene el patrón de un **driver de parser generado tipo LALR** (lookup sobre una pila de símbolos, con reducciones por `switch` sobre casos numéricos pequeños que manipulan una lista enlazada, consistente con detectar claves duplicadas al construir un diccionario). Es, con alta confianza por patrón de código, el motor de parsing de bajo nivel que subyace al parser de plist/XML ya documentado (`FUN_806aece0`). El crecimiento del buffer de salida se hace en incrementos de 4096 bytes antes de desbordar, sin falta de validación visible.

#### AMFI: `AMFIUnserializeXML`, un deserializador de plist completo

La función se llama literalmente `AMFIUnserializeXML`, y es un deserializador de plist completo, no un subconjunto reducido para entitlements. 24 strings referenciadas directamente desde su cuerpo lo confirman: mensajes de error reales de parser (`"syntax error"`, `"unexpected end of buffer"`, `"duplicate dictionary key"`, `"memory exhausted"`) y una función constructora por cada tipo de plist (`buildDictionary`, `buildArray`, `buildString`, `buildData`, `buildNumber`, `buildBoolean`), más los tokens de tipo/estructura (`array`, `dict`, `data`, `integer`, `key`, `plist`, `string`, `true`/`false`). Esto amplía lo que se puede afirmar: AMFI trae embebido su propio parser de plist completo, no solo lo necesario para entitlements, una superficie de parsing de mayor alcance de la que sugería la descripción genérica de "lexer/parser" usada hasta ahora.

Se buscaron específicamente las tablas de estado clásicas de un parser LALR compilado (arrays `yytable`/`yycheck`, el patrón textbook) y no se localizaron: los dos clústeres de datos referenciados desde la función resultaron estar completamente a cero (memoria de scratch reservada en carga, no constantes estáticas), y el resto del bloque `__const` del binario no contiene estructuras reconocibles como tablas LALR. Queda cerrado con evidencia de código, no por descarte: ni tablas LALR ni descenso recursivo. Las 6 strings `buildDictionary`/`buildArray`/etc. tampoco son funciones separadas: las seis se referencian desde el cuerpo de la propia `FUN_806adebc`, son labels inline, no puntos de llamada.

Decompilado el cuerpo completo y sus funciones auxiliares reales (lexer + 2 helpers de asignación), la arquitectura resulta ser un **único bucle externo con una máquina de tokenización que alimenta un nodo de pila gestionado a mano mediante una lista enlazada en el heap** (cada nodo de 0x30 bytes enlaza al anterior, con sentinel `0xffffffff` y una free-list de nodos reciclados). El grafo de llamadas es estrictamente descendente: cero autorreferencias, cero recursión mutua entre el parser y sus auxiliares. Es, en definitiva, un **parser iterativo de una sola pasada que simula el anidamiento de la pila de llamadas con una estructura propia en el heap**, una elección de ingeniería defensiva real que evita que un plist anidado profundamente pueda desbordar la pila de kernel, algo que un parser recursivo clásico sí podría sufrir.

#### AMFI: cadena de confianza propia, separada de CoreTrust

Las dos últimas funciones grandes de AMFI confirman que valida su propia cadena de confianza, separada de CoreTrust.

`FUN_806afdd0` (1926 bytes, 8 parámetros) es el orquestador de alto nivel: llama al validador de entitlements ya documentado, comprueba flags de desarrollo/producción, y delega en funciones externas que, verificado contra el catálogo de kexts, caen en el **`__TEXT` base del propio kernel XNU**, no en un kext. Son KPIs internas de acceso al blob de firma de código.

`FUN_806aca90` (1372 bytes) procesa un bucle de **exactamente 3 elementos**, extrayendo campos con helpers tipo DER y llamando a funciones que, verificado contra el catálogo, caen dentro de `com.apple.kec.corecrypto`, el mismo rango ya mapeado para CoreTrust y AppleImage4. El patrón (3 elementos, primitivas DER, llamadas directas a `corecrypto`) es consistente con validar una cadena de confianza de 3 niveles (root/intermedio/hoja), candidata razonable a un perfil de aprovisionamiento o una cadena de certificados específica de AMFI, separada de la validación CMS que hace CoreTrust, sin poder confirmar el propósito exacto por nombre.

**Cómo funciona internamente:** el rol de `AppleMobileFileIntegrity` (AMFI) es decidir si un proceso puede ejecutarse con una firma de código dada como válida (`CS_VALID`) y qué entitlements adicionales se le conceden. Opera *después* de que CoreTrust/AppleImage4 ya hayan validado criptográficamente la firma: no vuelve a verificar la criptografía desde cero, coherente con que no se encontró ni un solo `trap-on-overflow` en todo su binario, a diferencia de los dos kexts anteriores.

Su función principal de validación de entitlements primero acota el tamaño del blob (mínimo 8 bytes, máximo ~128KB) antes de tocar ningún byte, copia y null-termina, y delega en `AMFIUnserializeXML`: un deserializador de plist completo, no reducido a entitlements, con una arquitectura deliberadamente iterativa de una sola pasada que simula la pila de llamadas con una lista enlazada propia en el heap. Es una elección defensiva real para evitar que un plist anidado profundamente desborde la pila del kernel, algo que un parser recursivo clásico sí podría sufrir.

Un orquestador de alto nivel (`FUN_806afdd0`) comprueba el estado desarrollo/producción y delega en KPIs del propio kernel base, no de un kext, para acceder al blob de firma de código. Una función separada (`FUN_806aca90`) valida además una cadena de confianza propia de exactamente 3 niveles contra `corecrypto`, distinta de la validación CMS que hace CoreTrust: AMFI mantiene así su propia jerarquía de confianza en paralelo.

Quién lo llama: es consultado por el kernel en el camino de carga/ejecución de binarios y en la comprobación de entitlements privados (`com.apple.private.amfi.*` y otros catalogados). Lo que llama él es `corecrypto` (para su cadena de 3 niveles) y KPIs internas del kernel base.

#### Sandbox: mismo resultado negativo en trap-on-overflow, entitlements de SensorKit/HomeKit/Siri

2 coincidencias del patrón de bytes de `UDF`, ambas verificadas y descartadas: caen a mitad de instrucciones reales distintas. Sandbox no usa el fail-fast por instrucción indefinida en ningún punto verificable, a diferencia de CoreTrust/AppleImage4: su intérprete de bytecode usa saltos de error normales.

**Hallazgo positivo real:** sandbox sí referencia directamente entitlements de SensorKit, HomeKit y Siri (`com.apple.developer.sensorkit.reader.allow`, `com.apple.private.sensorkit.writer.allow`, rutas `/Library/Caches/com.apple.HomeKit`, `healthkit.AuthorizationService`). Tiene lógica específica para esos subsistemas, no solo genérica.

**Matiz honesto sobre el resultado negativo de [§3.9](sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md):** "no sobreviven nombres de perfil legibles" seguía siendo cierto en sentido estricto, pero el binario sí contiene cientos de strings en claro que los perfiles compilados referencian como operandos (nombres de mach-service como `backboardd`, `accessoryd`, `assetsd`; entitlements completos). El *contenido* comparado por las reglas está en claro, aunque el nombre del perfil en sí no.

Dato curioso de paso: aparece `absinthe-client` como nombre de mach-service, segunda aparición del nombre "Absinthe" en este análisis (la primera fue el endpoint `albert.apple.com/absinthe/...` del dyld cache). Confirma que es un nombre de proyecto interno real de Apple, reutilizado, sin relación con la herramienta de jailbreak histórica del mismo nombre.

Por último, se cerró el cabo suelto del propio motor SBPL: `FUN_80c75f7c`, la sub-función que los casos 8/9 usan para resolver sub-expresiones compuestas, queda confirmada. Compara un valor de 16 bits del propio bytecode contra una tabla secundaria con el mismo reordenamiento de bytes en ambos lados.

#### Sandbox: cruce con SandBlaster, nombres recuperados para 5 de 8 grupos de opcodes

Se clonó `SandBlaster` (github.com/malus-security/sandblaster), un decompilador académico de perfiles de sandbox binarios de Apple. El repo no trae una tabla estática de "operation names" de alto nivel, esos se extraen en runtime de cada kernelcache, pero sí trae, estática y versionada por build de iOS, la tabla de `filter_id`: el namespace de tipo de matcher de argumento de cada nodo interno del bytecode.

**Evidencia estructural fuerte, no solo semántica**: el rango de chequeo real del motor de este Watch es `[1, 0x45]` (69 valores). Comparando la densidad de esa tabla por versión de iOS, solo iOS13 e iOS14 tienen los 69 valores completos, sin huecos (idénticas entre sí en ese rango), y el límite superior exacto `0x45` coincide con el último id denso de esas dos versiones, ninguna otra. Se usó `filters_ios13.json` como referencia, por ser iOS13 contemporáneo de watchOS 6.3.

Del cruce por tipo de argumento, no solo posición numérica, **5 de 8 grupos de opcodes ya documentados tienen correspondencia de confianza alta/media-alta**: path matching literal/mount-relative-literal; direcciones de red local/remota; tres booleanos de rootless/datavault; tres strings-por-offset de boot-arg/xpc-service-name/signing-identifier.

**2 grupos no sostienen la premisa de "cuerpo idéntico" y quedan honestamente como "no determinado"**: no se fuerza un nombre sin base real.

**Dato que corrige una hipótesis previa del propio documento**: el cluster que se había especulado como "posible red/puertos" corresponde en realidad, por este cruce, a `kext-bundle-id`/`info-type`/`notification-name`/`notification-payload`/`semaphore-owner`, dominio de IPC/notificaciones, no de red.

Límite honesto del método: es un cruce por densidad numérica y heurística de tipo de argumento, no una verificación de identidad binaria. Apple no publica el código fuente, SandBlaster reconstruye su tabla por kernelcache concreto, y el Watch usa un SoC y un build distintos a cualquier iPhone de iOS13/14.

**Cómo funciona internamente:** el rol de `security.sandbox` es confinar a cada proceso a un conjunto de recursos permitidos (ficheros, red, IPC, entitlements), evaluando en tiempo de ejecución un programa ya compilado a bytecode SBPL, nunca reglas en texto plano. Eso explica por qué no sobreviven nombres de perfil legibles como string ([§3.9](sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md)), aunque sí el contenido comparado por esas reglas (nombres de mach-service, entitlements completos).

El núcleo es un único motor de evaluación, la función más grande de todo el binario, 7250 bytes: lee un byte de opcode con cursor, separa el bit alto como flag de negación independiente, valida que el opcode caiga en el rango `[1, 0x45]` (69 valores nominales, aunque varios rangos consecutivos comparten cuerpo idéntico, por lo que el número de operadores semánticamente distintos es menor), y despacha con un `switch` principal más 4 sub-dispatches anidados para operadores compuestos. Cada operador comprueba primero el "tipo de sujeto" del contexto de evaluación antes de actuar, y si no coincide vuelve al despacho exterior sin modificar estado. En arranque registra al menos 4 políticas MAC distintas por nombre, no una política monolítica.

Para primitivas criptográficas internas (por ejemplo HMAC) no delega en `corecrypto` como hacen CoreTrust/AppleImage4/AMFI: implementa su propia versión vectorizada con NEON/SIMD, confirmada por las constantes de padding exactas de RFC 2104 (`0x5c`/`0x36`).

Quién lo llama: el kernel lo consulta como capa de política de acceso, separada de AMFI (que decide qué binario puede ejecutarse) y de CoreTrust/AppleImage4 (que deciden qué está firmado), para subsistemas con entitlements propios ya confirmados en el binario (SensorKit, HomeKit, Siri).
