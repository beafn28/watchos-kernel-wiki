### 3.8 Los certificados raíz reales embebidos en `AppleImage4`, incluida una CA de test en un build de release

#### Los cuatro certificados reales

La sección `__TEXT,__const` de `AppleImage4` (`0x1f3c` bytes) no son datos opacos: son **DER binario de certificados X.509 reales**, localizados buscando la cabecera ASN.1 `30 82` (SEQUENCE, longitud en 2 bytes) y extrayendo cada candidato con su longitud exacta leída del propio ASN.1, luego validado: no solo "parece un certificado" sino **parseado con éxito por `openssl x509 -inform DER`**, que imprime subject/issuer/fechas de validez reales:

| Certificado | Subject = Issuer (self-signed) | Validez |
|---|---|---|
| Apple Root CA | `C=US, O=Apple Inc., OU=Apple Certification Authority, CN=Apple Root CA` | 2006-04-25 → 2035-02-09 |
| Apple Secure Boot Root CA - G2 | `CN=Apple Secure Boot Root CA - G2, O=Apple Inc., C=US` | 2014-12-19 → 2034-12-14 |
| Apple Secure Boot Root CA - G3 | `CN=Apple Secure Boot Root CA - G3, O=Apple Inc., C=US` | 2016-08-16 → 2036-08-11 |
| **`img4 test secp256r1 Root Certificate Authority`** | `CN=img4 test secp256r1 Root Certificate Authority, O=Apple, Inc., ST=California` | **2015-08-27 → 2025-08-24** |

Las tres primeras son esperables: son las CAs de producción contra las que IMG4 valida manifiestos de boot/firmware, sus nombres ya habían aparecido como strings sueltas, pero aquí se tiene el certificado completo, no solo el nombre. **La cuarta es la que vale la pena destacar**: una CA explícitamente nombrada como `test` (no de producción), autofirmada, con un periodo de validez que en el momento de compilación de esta build (agosto 2018) aún tenía **7 años por delante**, embebida en el binario de un kext marcado `RELEASE` (no `DEVELOPMENT`/`DEBUG`) que se distribuyó a dispositivos reales de usuarios finales.

**Lo que esto NO confirma (para no sobre-afirmar):** no se ha demostrado que esta CA de test sea efectivamente de confianza en tiempo de ejecución en un dispositivo en estado de producción. Las propiedades `certificate production status` / `certificate security mode` encontradas como strings en [§3.6](sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md) sugieren que el propio manifiesto IMG4 declara en qué "dominio de seguridad" fue firmado, y es plausible, aunque no confirmado, que el código de `AppleImage4` solo acepte cadenas ancladas en la CA de test cuando el fusible de hardware del chip está en modo no-producción: exactamente el tipo de comprobación que registra `effective-production-status-ap`. **Confirmar o descartar esto, si el firmware acepta un manifiesto firmado por esta CA de test en un Watch2,3 de producción real, sería la confirmación más fuerte posible, y queda como el siguiente paso de investigación más valioso de todo este trabajo.**

#### La tabla de anclas de confianza

Cada puntero a certificado vive en una tabla de 4 entradas dentro de `__DATA,__nl_symbol_ptr`, espaciadas exactamente cada 8 bytes. Los 4 bytes siguientes a cada puntero no son una longitud: son **otro puntero**. La tabla es un array de pares `{puntero_inicio, puntero_fin}` (idioma C++ de rango begin/end, no `{ptr, len}`). Restando ambos punteros para las 4 entradas y comparando contra el tamaño real del DER ya validado con `openssl`, coincide en los 4 casos con un margen de 1-2 bytes, consistente con padding de alineación, no con error de medición:

| Certificado | `end − start` (bytes) | Tamaño DER real (openssl) |
|---|---|---|
| Apple Root CA | 1216 | 1215 |
| Secure Boot G2 | 1376 | 1374 |
| Secure Boot G3 | 1120 | 1118 |
| TEST CA secp256r1 | 552 | 551 |

Se buscó en todo `__TEXT,__text` (las `0x4dec` bytes completas de código de `AppleImage4`, no una muestra) alguna instrucción que cargara la dirección *base* de esta tabla, por el patrón `movw/movt/add-pc` visto en el resto del binario, por literal pool `ldr [pc,#imm]`, y por `adr` directo. No se encontró ningún acierto, ni código que referencie directamente los strings `certificate-production-status` / `effective-production-status-ap` por ninguno de esos tres métodos. La conclusión más plausible, no una suposición sin base: la lógica que decide qué CA aceptar casi con toda seguridad no está hardcodeada por rama de código con constantes individuales. Es **dirigida por datos**, una tabla genérica de propiedades en `__DATA,__const` que un único validador recorre en bucle, consistente con los mensajes de error genéricos vistos en [§3.6](sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md) como `"non-sensical comparison for Boolean"` / `"property does not exist in manifest"`.

#### La tabla genérica de propiedades

La tabla genérica de propiedades se localizó y decodificó por completo. Buscando en `__DATA,__const` punteros de 4 bytes que cayeran dentro del rango de `__TEXT,__cstring` (donde viven todos los nombres de propiedad de [§3.6](sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md)) aparecieron **43 punteros**, agrupados en entradas de tamaño fijo exacto: 96 bytes (`0x60`), separadas uniformemente. Se volcó la entrada completa de tres propiedades distintas (`chip epoch`, `certificate production status`, `effective production status`) y se comparó campo a campo.

![el validador real de la tabla de propiedades IMG4, con sus 7 punteros de función compartidos entre propiedades resueltos](../../assets/img/ghidra_real_validador_tabla_propiedades.png)

Estructura confirmada de cada entrada de 96 bytes:

| Offset | Contenido confirmado |
|---|---|
| `+0x00` | puntero al nombre humano (`"chip epoch"`) |
| `+0x04` | puntero al slug (`"chip-epoch"`) |
| `+0x0c`/`+0x10`/`+0x14`/`+0x18` | 4 enteros, varían por propiedad (ancho de bits / rango válido, no identificados con certeza del todo) |
| `+0x1c` … `+0x34` | **7 punteros a función, idénticos en las 3 propiedades comparadas** |
| `+0x38` | **tag FourCC real del wire-format IMG4** (`'CHIP'`, `'CSEC'`, `'ESEC'`, coincide con la nomenclatura pública conocida del formato IMG4 de Apple) |
| `+0x48` | puntero al descriptor de *tipo* (`"uint32"` para chip epoch; `"bool"` para los dos campos de production/security status) |
| `+0x5c` | un 8º puntero a función: idéntico entre las dos propiedades `bool` (`certificate-` y `effective-production-status`), distinto para la propiedad `uint32` (`chip epoch`) |

Los 7 primeros punteros de función son el **mismo validador genérico para absolutamente cualquier propiedad**: no hay rama de código especial para `certificate-production-status` frente a `chip-epoch`. El único puntero que cambia (`+0x5c`) lo hace por tipo de dato declarado (`bool` vs `uint32`), no por nombre de propiedad. Esto confirma, con evidencia de datos reales, que la arquitectura de esta capa es genuinamente data-driven: Apple no "trata distinto" a la propiedad de production-status en el nivel de parsing. El trato distinto, si existe, tiene que ocurrir en una capa posterior, en quien *usa* el valor ya extraído, no en quien lo extrae.

Se desensambló el primer puntero de función compartido (`0x80dfd514`): resultó ser un helper genérico de suma de offsets con verificación de overflow (lee un campo, lo suma a un argumento, comprueba acarreo con `adc`, y si hay overflow salta a una instrucción `trap`), el mismo patrón de fail-fast que se documentó en CoreTrust en [§3.5](sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md). Esto confirma el mismo patrón defensivo en un segundo kext independiente, reforzando que es un estilo de codificación consistente de Apple en este tipo de parsers, no una coincidencia aislada.

Dónde queda la pregunta abierta, con precisión: la comparación real entre el valor de `certificate-production-status` extraído del manifiesto y el estado real del fusible de hardware del chip no ocurre en esta tabla de descriptores, que es puramente de parsing/extracción. Tiene que ocurrir en la función de más alto nivel que consume estos valores ya extraídos, candidata más probable la rama de despacho por vtable (`+0x88`) mencionada en [§3.7](sec3-010-3-7-reconstruccion-del-flujo-de-control-real-la-ruta-exacta-que-lee-el.md) y no explorada. Localizar y desensamblar esa función concreta es el siguiente paso real, y es sustancialmente más trabajo: hay que encontrar primero qué llama a la rutina que recorre esta tabla, y seguir el valor devuelto.

#### Revisión: la tabla no es puramente genérica

Decompilando las 181 funciones de `AppleImage4` con Ghidra se encontró la función real que recorre la tabla completa (`0x80dfe1c8`, 966 bytes, bucle de 19 iteraciones: `while (uVar12 < 0x13)`, `0x13`=19 en hexadecimal). A diferencia de la conclusión anterior, esta función sí contiene comparaciones especiales contra descriptores de propiedad concretos (`if (iVar13 == *(int*)(DAT_80dfe5a0+...))`, repetido para al menos 4 direcciones distintas): no todo es genéricamente data-driven. Hay al menos una propiedad que recibe tratamiento especial al comparar contra el "chip" base (`iVar11`, resuelto antes del bucle) y al menos otras 3 que se comparan contra punteros fijos distintos. Una de esas ramas especiales hace una comparación de 20 bytes exactos (`0x14`, tamaño de un digest SHA-1) vía el comparador tipo `memcmp` ya identificado; casi con certeza corresponde a la verificación del campo `digest`/`boot-manifest-hash`.

Las 5 direcciones PIC involucradas en esta revisión se resolvieron, y las 5 caen dentro de `__DATA,__const` (la misma región de la tabla de propiedades de esta sección), pero no coinciden de forma limpia con el stride de 96 bytes asumido para las 20 entradas ya catalogadas por nombre: el resto cae en offsets fraccionarios respecto a ese stride.

Esto admite dos lecturas, y no se puede determinar cuál con el tiempo disponible. La primera es que haya más de 20 entradas en la tabla real: el bucle itera 19 veces, un número cercano pero no idéntico a los 20 nombres catalogados, lo cual ya es sospechoso, y el catálogo de esta sección estaría incompleto. La segunda es que estas comparaciones especiales apunten a una sub-estructura relacionada pero distinta de la tabla de nombres. No se afirma cuál de las 20 propiedades nombradas corresponde a cada comparación especial: sería inventar una correspondencia que no se puede sostener con la evidencia reunida.

Lo que sí se puede afirmar con la evidencia en mano es que la arquitectura no es puramente genérica: hay trato especial para al menos 4 propiedades, con la del digest/hash de 20 bytes siendo la única identificable por comportamiento, no por dirección, con razonable confianza.
