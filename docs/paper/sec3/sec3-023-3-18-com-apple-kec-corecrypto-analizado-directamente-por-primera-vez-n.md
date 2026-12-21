### 3.18 `com.apple.kec.corecrypto`: analizado directamente, no solo como destino de llamadas externas

A lo largo de esta investigación se hizo referencia constante al rango de direcciones de `corecrypto` como destino de decenas de llamadas desde CoreTrust, AppleImage4 y AMFI, pero nunca se había extraído ni analizado el kext en sí. Se extrajo del kernelcache de watchOS 6.3 (`0x8064e000`, `0x55000` bytes: 348.160, coincide exacto con el tamaño ya citado en [§3.3](sec3-006-3-3-nota-metodologica-el-numero-de-version-de-un-kext-no-es-fiable.md) para este kext desde el diff de versión), confirmado como Mach-O `KEXTBUNDLE` ARMv7k válido.

**Versión exacta confirmada por string:** `corecrypto-866.100.30`, con rutas de build reales (`corecrypto_kext/corecrypto_kext.c:125`, `cc/src/cc_abort.c:26`).

**El catálogo de algoritmos, confirmado por nombre de función real** (la suite de autotest FIPS 140-2 embebida, funciones `fipspost_post_*`, no por suposición de qué podría tener un kext llamado "corecrypto"): AES (ECB, CBC, CCM, GCM, XTS), TDES-CBC, RSA (`ccrsa_sign_pkcs1v15`, `ccrsa_verify_pkcs1v15`, confirma por nombre lo que antes solo se infería por las claves pineadas de CoreTrust), ECDSA y ECDH (`ccec_generate_key_fips`, `ccec_pairwise_consistency_check`, confirma el soporte ECDSA ya inferido en [§3.12](sec3-018-3-12-segunda-tanda-resolucion-del-oid-pendiente-los-14-llamadores-de-l.md) desde fuera), HMAC (coherente con la implementación SIMD ya encontrada dentro de sandbox en [§3.16](sec3-021-3-16-barrido-final-individual-sobre-amfi-sandbox-y-las-funciones-media.md)), y DRBG en variantes CTR y HMAC.

**Hallazgo no buscado:** strings `ccss_shamir_poly_coefficient` y `"Attempt to copy x value of share out of share bag with invalid share index"` confirman una implementación de **reparto de secretos tipo Shamir** embebida en el kernel: no documentado en ningún punto anterior de esta investigación, y sin relación obvia con el uso de corecrypto ya visto desde CoreTrust/AppleImage4/AMFI (parsing de certificados y firmas). No se determinó para qué subsistema del dispositivo se usa.

![el string `ccss_shamir_poly_coefficient` junto a strings de RSA y Miller-Rabin, confirmando la implementación de Shamir embebida](../../assets/img/ghidra_real_corecrypto_shamir.png)

Localizada y decompilada la función que consume ese string de error (`FUN_80669954`, dirección `0x80669954`): es el getter real de coeficiente del polinomio Shamir, con guardia de límites explícita antes del acceso:

```
if ((uint)param_1[1] < param_2) { FUN_806785d0("ccss_shamir_poly_coefficient with index..."); }
return param_1 + *(int*)param_1 * param_2 + 2;
```

Es un patrón "comprueba, aborta si falla, si no calcula la dirección del elemento del array" idéntico en estructura al resto de accesos a buffer ya vistos en CoreTrust/AppleImage4. Confirma que no es solo un string suelto sin código detrás: hay un guardado de límites real sobre el acceso al polinomio compartido.

![la función real que indexa el polinomio de Shamir, con su chequeo de límites explícito antes del acceso](../../assets/img/ghidra_real_corecrypto_shamir_func.png)

**Dato curioso de depuración:** strings de parámetros RSA-CRT en claro (`m = 0x`, `e = 0x`, `d = 0x`, `p = 0x`, `q = 0x`, `dp = 0x`, `dq = 0x`, `qinv=0x`): son los nombres textbook exactos de esos parámetros, consistentes con código de depuración que, si se activara, volcaría estos valores (no son secretos reales embebidos, son plantillas de formato de log).

**Negativo confirmado, dato de contraste arquitectónico real:** sobre el desensamblado completo del `__text` (82.052 líneas verificadas, sin truncar), **cero instrucciones `trap`**: a diferencia de CoreTrust, AppleImage4 y sandbox, que usan el patrón fail-fast de forma sistemática. Consistente con la arquitectura: corecrypto opera sobre buffers de tamaño fijo conocido en tiempo de compilación para la mayoría de sus primitivas, no parsea bytes de entrada no confiable de longitud variable: esa responsabilidad es de sus llamadores (CoreTrust/AppleImage4), que sí necesitan el patrón fail-fast.

#### Tablas criptográficas verificadas con Ghidra

Cuatro tablas de constantes confirmadas byte-exacto contra sus referencias públicas, con el código consumidor real aislado solo para una de las cuatro:

- **AES S-box (directa e inversa): CONFIRMADO con código real.** Tabla directa en `0x80689d38` y tabla inversa en `0x80689e38`, ambas comparadas byte a byte contra las tablas Rijndael estándar: match exacto, 256/256 bytes en las dos. La tabla directa tiene **16 xrefs reales** desde una única función (490 bytes): carga la tabla vía GOT indirecto, hace 4 lookups por byte rotado de una palabra de 32 bits, los combina con XOR encadenado contra bytes de clave leídos secuencialmente: estructura consistente con **key-schedule/SubWord de AES-128/192/256** (ramas explícitas para Nk=4/6/8), no con una ronda de cifrado completa. La tabla inversa, en cambio, tiene **cero xrefs** en todo el binario con los 3 idiomas de direccionamiento PIC probados, hipótesis razonable sin confirmar: el camino de descifrado AES no está presente/alcanzable en este kext (solo hace falta cifrar para verificación de firmware).
- **Constantes de ronda SHA-256 (K[0..63]): CONFIRMADO, consumidor no aislado.** Las 64 constantes, verificadas palabra a palabra contra FIPS 180-4, viven en un literal pool embebido en `__text` (no en `__const`). Dos funciones físicamente colindantes no referencian ese literal con ninguna instrucción `ldr rX,[pc,#n]`: la función real que indexa la tabla no se localizó.
- **Curva P-256 (secp256r1): struct completo confirmado, consumidor no localizado.** En `0x806a05c0` hay un struct estilo `cczp_t` (5 punteros a función + orden de curva + primo), y el primo embebido en `0x806a05e0` coincide byte a byte con el primo NIST P-256 real (`FFFFFFFF00000001...FFFFFFFF`). Cero xrefs al struct: los 5 punteros a función son candidatos a callers indirectos vía `blx`, pero Ghidra no traza xrefs de tablas de función en C sin modelado de vtable, así que quedan sin resolver.

**Trabajo pendiente real:** confirmar a nivel de código el consumidor de las constantes de ronda SHA-256 y del struct de la curva P-256 (ambos aislados solo como datos, no como código que los usa).

**Cómo funciona internamente:** `corecrypto` resuelve un problema de reutilización: da al resto del kernel (CoreTrust, AppleImage4, AMFI) un único proveedor de primitivas criptográficas (AES, RSA, ECDSA/ECDH, HMAC, DRBG) en vez de que cada kext reimplemente su propia cripto. Internamente es una biblioteca de funciones C planas organizadas por familia de algoritmo (`ccrsa_*`, `ccec_*`, `fipspost_post_*` para el autotest FIPS 140-2 que corre al arrancar), sin ninguna clase IOKit ni `UserClient`: no tiene superficie hacia userspace, solo hacia el resto del kernel.

Opera sobre tablas de constantes fijas embebidas (S-box de AES, constantes de ronda SHA-256, parámetros de la curva P-256) referenciadas directamente desde las funciones de cada primitiva. Eso explica por qué no usa el patrón fail-fast (`trap`) ya visto en otros kexts: trabaja con tamaños conocidos en tiempo de compilación, no con bytes de longitud variable de un atacante, esa responsabilidad queda en sus llamadores.

En el flujo ya documentado en [§3.5](sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md)/[§3.6](sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md)/[§3.9](sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md), es la capa final a la que CoreTrust y AppleImage4 delegan la verificación criptográfica de firmas tras haber parseado y acotado el buffer de entrada, probablemente también consumida por AMFI. El reparto de secretos tipo Shamir encontrado aquí no tiene consumidor identificado en el resto de la investigación.
