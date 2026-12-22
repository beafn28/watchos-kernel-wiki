## `AppleImage4`: parser IMG4 y UserClient

*El detalle técnico completo de este capítulo está repartido entre [§3.6](../paper/sec3/sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md), [§3.7](../paper/sec3/sec3-010-3-7-reconstruccion-del-flujo-de-control-real-la-ruta-exacta-que-lee-el.md) y [§3.8](../paper/sec3/sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md) del whitepaper.*

### dos clases C++ reales, confirmadas por el constructor, no por un string suelto

A diferencia de CoreTrust, `AppleImage4` sí tiene `__mod_init_func`: dos punteros a constructores estáticos de C++. Los decompilé con Ghidra forzando el registro de contexto `TMode` (Thumb) manualmente, porque al crear la función directamente Ghidra la interpretó en modo ARM de 32 bits puro y el resultado era basura, y resultaron ser llamadas reales al constructor `OSMetaClass::OSMetaClass(this, className, superClass, classSize)`:

```c
// 0x80dfecc4
OSMetaClass(&slot_bss_88_bytes, "AppleImage4", superclass_got, 0x58);

// 0x80dff518
OSMetaClass(&slot_bss_128_bytes, "AppleImage4UserClient", superclass_got, 0x80);
```

`AppleImage4UserClient` no es un string suelto del `Info.plist` para matching de `IOKitPersonalities`: es una clase C++ real, con vtable propia y tamaño de instancia de 128 bytes, registrada en el sistema de metaclases de IOKit. Eso significa que, en teoría, es instanciable y alcanzable desde espacio de usuario vía `IOServiceOpen` + `IOConnectCallMethod`. No lo invoqué: no tenía el reloj conectado durante ningún momento de este análisis, todo fue estático sobre el firmware descargado. Pero es la superficie de ataque más concreta y mejor fundamentada de todo este trabajo para quien quiera continuar por ahí con el dispositivo físico delante.

El cuarto argumento de ambos constructores (`superclass_got` arriba) lo había dejado sin resolver todo este tiempo. Lo resolví al final: son dos direcciones **distintas** para cada clase, y las dos caen dentro del `__DATA` del kernel base, no del prelink de otro kext. Es decir, `IOService` e `IOUserClient` (sus superclases más probables, sin poder confirmarlo por nombre sin símbolos) están compiladas dentro del propio kernel en esta versión de XNU, no como kexts separados. Dos clases, dos bases distintas: exactamente lo que cabría esperar de un driver y su interfaz de usuario asociada.

Busqué explícitamente la tabla real de despacho de esa clase (el equivalente a `IOExternalMethodDispatch`, el mecanismo público de IOKit por el que `externalMethod()` resuelve qué función interna llamar según el selector que llega por `IOConnectCallMethod`). Dos intentos fallaron: arrays de structs de cinco campos con enteros pequeños (0-8) en `__DATA,__const` (dos falsos positivos: los mismos siete punteros genéricos del descriptor de propiedad coincidiendo por casualidad numérica) y un switch grande sobre un selector, que tampoco apareció.

El tercer intento sí dio algo, y de forma incidental: busqué el puntero crudo de una función ya catalogada (`FUN_80dff490`, un candidato a getter de propiedad tipo `copyProperty`) en todo el binario, y apareció una única vez, en `__DATA,__const`, con esta forma alrededor:

```
0x80e061d0: puntero a funcion
0x80e061d4: 0x0
0x80e061d8: FUN_80dff490
0x80e061dc: 0x1
0x80e061e0: 0x0
0x80e061e4: 0x1
0x80e061e8: 0x100        ; 256 — EXACTO el limite de buffer ya observado en el comportamiento de esta funcion
0x80e061ec: otro puntero a funcion
0x80e061f0: 0x3
0x80e061f4: 0xffffffff   ; sentinela de tamaño variable
```

`{función, scalarIn, structIn, scalarOut, structOut}`: el struct público `IOExternalMethodDispatch`, campo a campo. Los dos intentos anteriores no lo vieron porque buscaban enteros pequeños en los cuatro campos de contexto; aquí dos de los tres valores visibles (`0x100`, `0xffffffff`) quedan fuera de ese rango y el filtro los descartaba sin mirarlos.

Un cuarto intento sí dio la confirmación que faltaba: encontré una única xref real a esta tabla, desde una función de 100 bytes que la indexa con el stride exacto de `IOExternalMethodDispatch` (20 bytes) y el mismo patrón de chequeo de overflow en la multiplicación que aparece en toda esta investigación. Pero el código solo acepta **dos selectores válidos**, 0 y 1. No las tres entradas que había catalogado: la tercera nunca se usa desde aquí.

Decompilé las dos funciones de esos dos selectores esperando que fueran la puerta de entrada real al parser de manifiestos. No lo son. La del selector 0 asigna un objeto de 128 bytes y lo inicializa con dos llamadas al kernel base: nada de `corecrypto`, nada de la función de entrada ya documentada, nada del `memcpy` de arriba. La del selector 1 es más corta todavía: `return constante_global;`, sin parámetros, sin lógica. Y hay un detalle en el propio código que explica por qué: el puntero que se lee de la tabla no se llama directamente, solo se comprueba que no sea nulo y se pasa como dato a una llamada virtual sobre un *tercer* objeto, distinto, en un offset de vtable muy alto (`+0x348`). Las dos funciones de la tabla son, con toda probabilidad, valores de capacidad que ese tercer objeto consulta antes de decidir qué hacer, no el código que procesa lo que llega de `IOConnectCallMethod`.

Así que corrijo mi propio entusiasmo de un párrafo atrás: la tabla existe y se usa de verdad, eso queda confirmado. Pero no cierra el círculo hasta el parser: la puerta real, si pasa por esta clase, está en ese tercer objeto sin identificar. Mismo límite que la vtable `+0x88` de antes, otra vez.

### la función de entrada: dispatch, cast dinámico, y la única ruta al nonce

La función que coordina gran parte del parsing del manifiesto (`0x80dfdf14`) tiene este aspecto, resumido:

```c
void FUN_80dfdf14(int param_1,int param_2,undefined4 param_3,undefined4 param_4,uint *param_5)
{
  int local_1c = *DAT_80e050c8;          // valor del stack canary al entrar

  if (param_2 - 1U < 2) {                 // param_2 en {1, 2}
    ...
    uVar2 = (**(code**)(*(int*)*puVar1 + 0x88))(*puVar1, param_3);   // llamada virtual, offset +0x88
    piVar3 = thunk_EXT_FUN_803793e8(uVar2, *DAT_80e05150);            // patron OSDynamicCast
    if (piVar3 == NULL) { uVar2 = 0x60; goto LAB_80dfdfc8; }
    uVar4 = (**(code**)(*piVar3 + 0x4c))(piVar3);                     // getLength() probable de OSData
    if (uVar6 < uVar4) { uVar2 = 0x54; goto LAB_80dfdfc8; }
    ...
  } else {
    // rama "selector no es 1 ni 2"
    if (*(int*)(param_1+0x10)==0 ||
        thunk_EXT_FUN_80df8a78(*(int*)(param_1+0x10), buffer, &longitud) != 0)
      { uVar2 = 2; goto LAB_80dfdfc8; }   // AppleMobileApNonce
    if (longitud_esperada < longitud) { uVar2 = 0x54; goto LAB_80dfdfc8; }
    ...
  }
  if (*DAT_80e050c8 != local_1c)           // comprueba el canary al salir
    thunk_EXT_FUN_80009972(uVar2);         // panic si cambió
}
```

Tracé esto dos veces, por vías completamente independientes: primero a mano, instrucción a instrucción, con `capstone`; después decompilando desde cero con el decompilador real de Ghidra, sin mirar mi trabajo anterior mientras lo hacía. El resultado coincidió exacto en ambos casos: es la validación cruzada más sólida de todo este trabajo. Confirma: un stack canary estándar (`___stack_chk_guard`, que había identificado al principio solo por aparecer 21 veces en el binario y ahora confirmado por posición y uso); un cast dinámico real (`OSDynamicCast`/`safeMetaCast`) sobre el resultado de una llamada virtual; dos llamadas que, por offset de vtable (`+0x4c`, `+0x68`) y orden de uso, son consistentes con `getLength()`/`getBytesNoCopy()` de la clase pública `OSData`; y, en la rama "else", la **única** ruta de todo el binario que llama a `AppleMobileApNonce`, el driver que gestiona el nonce anti-replay del dispositivo.

La función tiene catorce referencias cruzadas, no una. Las rastreé todas: son catorce funciones casi idénticas, contiguas en un rango de 728 bytes, cada una resolviendo su propio puntero PIC a un objeto distinto, leyendo de él el selector de despacho y un valor asociado, y delegando en la función de entrada. El selector nunca es una constante literal en ninguna de las catorce: siempre se lee dinámicamente. Es consistente con catorce accesores de propiedad autogenerados, uno por cada campo del manifiesto con getter propio (de las diecinueve o veinte propiedades catalogadas más abajo, no determiné por qué exactamente catorce tienen accesor dedicado y las demás no). Ninguna de las catorce tiene lógica de validación propia; todo pasa por la función de entrada.

### la misma función, ahora instrucción a instrucción

El prólogo guarda el canary con el mismo patrón de doble indirección que CoreTrust, confirmando que ambos kexts comparten la misma implementación de protección de pila del kernel:

```asm
80dfdf14  push    {r4, r5, r6, r7, lr}
80dfdf16  add     r7, sp, #0xc
80dfdf18  str     r8, [sp, #-4]!
80dfdf1c  sub     sp, #0x48
80dfdf1e  mov     r4, r3                  ; r4 = param_4, se guarda para mas tarde
80dfdf20  movw    r3, #0x7198
80dfdf24  movt    r3, #0x0
80dfdf28  ldr.w   r8, [r7, #0x8]          ; r8 = param_6, el 5o argumento real
80dfdf2c  add     r3, pc                  ; r3 = 0x80e050c8
80dfdf2e  ldr     r3, [r3]                ; primer nivel: GOT -> puntero al canary
80dfdf30  ldr     r3, [r3]                ; segundo nivel: valor real del canary
80dfdf32  str     r3, [sp, #0x44]
```

`0x80e050c8` resuelve a `0x804b3000`, una dirección dentro del `__DATA` del kernel base, fuera de este kext. Confirma sin ambigüedad que es el mismo slot global `___stack_chk_guard`, no un dato propio de `AppleImage4`.

El despacho por selector usa un truco de una sola resta para cubrir dos valores a la vez:

```asm
80dfdf34  subs    r3, r1, #0x1
80dfdf36  cmp     r3, #0x1
80dfdf38  bhi.n   0x80dfdf92              ; si (param_2-1) > 1, el selector NO es {1,2} -> salta al "else"
```

`(param_2 - 1) > 1` es falso únicamente cuando `param_2` vale 1 o 2: una resta y una comparación hacen el trabajo de dos `if` separados. Dentro de esa rama, la selección del sub-objeto y la llamada virtual se resuelven así:

```asm
80dfdf3a  ldr.w   r6, [r8]                ; r6 = *param_6 (longitud esperada)
80dfdf3e  cmp     r1, #0x1
80dfdf40  ite     ne
80dfdf42  addne   r0, #0xc                ; si param_2 != 1: usa param_1+0xc
80dfdf44  addeq   r0, #0x8                ; si param_2 == 1: usa param_1+0x8
80dfdf46  ldr     r0, [r0]                ; r0 = puntero al sub-objeto elegido
80dfdf48  ldr     r1, [r0]                ; r1 = vtable de ese sub-objeto
80dfdf4a  ldr.w   r3, [r1, #0x88]         ; r3 = vtable[0x88] -> metodo virtual (slot 34)
80dfdf4e  mov     r1, r2                  ; segundo argumento de la llamada
80dfdf50  blx     r3                      ; metodo(this=r0, param_3)
```

El `ite ne` (if-then-else de Thumb-2, dos instrucciones condicionales encadenadas) decide en una sola pareja si usar `param_1+0x8` o `param_1+0xc`, dos sub-objetos distintos del mismo contenedor, elegidos por el mismo selector que ya decidía la rama exterior.

El dato que no se ve leyendo solo el pseudo-C: tras el cast dinámico, la función llama **dos veces** al mismo slot de vtable (`+0x4c`), no una:

```asm
80dfdf64  ldr     r0, [r5]
80dfdf66  ldr     r1, [r0, #0x4c]
80dfdf68  mov     r0, r5
80dfdf6a  blx     r1                      ; PRIMERA llamada a vtable+0x4c — solo para comparar
80dfdf6c  cmp     r6, r0
80dfdf6e  blo     0x80dfdfb4              ; si la longitud esperada es menor, error 0x54

80dfdf70  ldr     r0, [r5]
80dfdf72  ldr     r1, [r0, #0x4c]
80dfdf74  mov     r0, r5
80dfdf76  blx     r1                      ; SEGUNDA llamada al MISMO slot
80dfdf78  mov     r6, r0                  ; esta vez SI se guarda el resultado
```

La primera llamada es de solo lectura, para validar la longitud antes de comprometerse; la segunda se queda con el valor real y lo usa para la copia. No es una llamada redundante por error de compilación: es doble verificación deliberada.

La rama del nonce, completa, con un detalle que vale la pena señalar:

```asm
80dfdf98  ldr     r0, [r0, #0x10]         ; r0 = *(param_1 + 0x10)
80dfdf9a  cbz     r0, 0x80dfdfa6          ; si NULL, return 0x2
80dfdf9c  add     r1, sp, #0x10           ; buffer de salida, 16 bytes en pila
80dfdf9e  add     r2, sp, #0xc            ; puntero a la longitud
80dfdfa0  bl      0x80e02358              ; AppleMobileApNonce
80dfdfa4  cbz     r0, 0x80dfdfae          ; si retorno == 0, continua
...
80dfdfae  ldr     r2, [sp, #0xc]
80dfdfb0  cmp     r5, r2
80dfdfb2  bhs     0x80dfdfb8              ; bhs = "higher or same", comparacion SIN SIGNO
```

`bhs` en vez de `bge`: la comparación de longitudes es explícitamente sin signo. Es el detalle correcto a nivel de instrucción: una comparación con signo en este punto exacto es el tipo de error que permitiría a un valor negativo disfrazarse de longitud válida y colarse por debajo del chequeo. Aquí no pasa.

### el memcpy compartido, confirmado por código

Desde el principio de esta investigación había una primitiva de bajo nivel, en modo ARM puro (no Thumb, raro en un kernelcache que es casi todo Thumb-2), compartida entre CoreTrust y AppleImage4. La había etiquetado como "candidata a `memcpy`" solo por el patrón de tres argumentos en el sitio de llamada (`dst, src, len`), nunca había mirado su cuerpo. Está en el kernel base, no en ningún kext, así que la pude desensamblar directamente del mismo kernelcache que ya tenía:

```asm
80008e28  cmp   r2, #0
80008e2c  cmpne r0, r1
80008e30  bxeq  lr                 ; atajo: longitud 0 o mismo puntero, nada que hacer
80008e3c  subhs r3, r0, r1
80008e40  sublo r3, r1, r0
80008e44  cmp   r3, r2
80008e48  blo   <ruta de solapamiento>   ; detecta si origen/destino se solapan
...
80008e78  ldm   r1!, {r3,r4,r5,r6,r8,sl,fp,ip}   ; carga multiple, 32 bytes de golpe
80008e7c  pld   [r1, #0x20]                        ; prefetch
80008e80  stm   r0!, {r3,r4,r5,r6,r8,sl,fp,ip}    ; guarda multiple
```

Esto zanja la duda: es un `memcpy`/`memmove` optimizado a mano para ARMv7, con detección real de solapamiento de regiones (lo que lo hace seguro como `memmove`, no solo un `memcpy` ingenuo), transferencias en bloque de hasta 32 bytes con hints de prefetch, y, lo que más me gustó encontrar, un truco de bits para el resto final: coge los 2 bits bajos del tamaño restante, los mete directamente en los flags del procesador (`lsl` + `msr apsr_nzcvq`), y despacha la copia de 1/2/4 bytes sobrante con instrucciones condicionales (`ldrbvs`/`ldrhhs`/`ldreq`) en vez de un bucle. Es el mismo estilo que el `memcpy` publicado de `libplatform` de Apple para otras arquitecturas: confirma que ambos kexts llaman al mismo `memcpy` interno del kernel, no a una función propia de ninguno de los dos.

El epílogo cierra el círculo del canary, resolviendo exactamente el mismo slot GOT que en el prólogo:

```asm
80dfdfc8  ldr     r1, [sp, #0x44]         ; valor guardado al entrar
80dfdfd2  add     r2, pc                  ; mismo calculo PIC -> 0x80e050c8 otra vez
80dfdfd4  ldr     r2, [r2]
80dfdfd6  ldr     r2, [r2]                ; valor actual
80dfdfd8  subs    r1, r2, r1
80dfdfda  ittt    eq
80dfdfdc  addeq   sp, #0x48
80dfdfde  ldreq.w r8, [sp], #4
80dfdfe2  popeq   {r4, r5, r6, r7, pc}    ; si coincide, retorno normal
80dfdfe4  bl      0x80e023d8              ; si NO coincide, abort sin retorno
```

Si el valor cambió entre la entrada y la salida (overflow de pila real), el bloque `ittt eq` de tres instrucciones condicionales no se ejecuta, y el control cae directo a una llamada de abort sin pasar nunca por el `pop`.

### la tabla de diecinueve propiedades, y una corrección sobre la marcha

Cada campo del manifiesto IMG4 (`chip-id`, `board-id`, `ecid`, `certificate-production-status`, `ap-nonce-hash`, y así hasta diecinueve) tiene un descriptor de 96 bytes en `__DATA,__const`. Localicé cuarenta y tres punteros desde esa región hacia los nombres de propiedad en `__cstring`, y una entrada completa tiene esta forma:

```
+0x00  puntero al nombre humano   ("chip epoch")
+0x04  puntero al slug            ("chip-epoch")
+0x1c..+0x34  siete punteros a función — IDÉNTICOS en las tres entradas comparadas
+0x38  tag FourCC real del wire-format IMG4   ('CHIP', 'CSEC', 'ESEC'...)
+0x48  puntero al descriptor de tipo ("uint32", "bool"...)
+0x5c  un octavo puntero — cambia por TIPO, no por propiedad
```

La primera lectura de esto fue: parsing genérico puro, cada propiedad tratada exactamente igual, sin casos especiales en el código. Esa lectura estaba equivocada a medias. La función que recorre en bucle las diecinueve entradas (`0x80dfe1c8`, 966 bytes) sí compara, en varios puntos, la dirección del descriptor actual contra al menos cuatro punteros fijos específicos: una de esas ramas hace una comparación de exactamente veinte bytes, el tamaño de un digest SHA-1, casi con certeza el campo `digest`/`boot-manifest-hash`. Corrijo aquí mi propia conclusión anterior en vez de dejarla como estaba: no es puramente genérico a ese nivel. Lo que sí confirmé después, decompilando otra función (`0x80dfedd4`, un switch de cinco casos que coincide exacto con los cinco tipos ya vistos como string: `bool`, `uint32`, `uint64`, `data`, `crypto`), es que existe un segundo nivel, más bajo, que sí es genérico por tipo declarado. Las dos cosas son ciertas al mismo tiempo: hay trato especial para algunas propiedades concretas en el nivel de recorrido, y hay parsing genérico por tipo en el nivel de extracción de valor. No es una contradicción: es que al principio solo estaba mirando un nivel.

El comparador referenciado por ese octavo puntero (`+0x5c`) lo encontré en dos funciones casi gemelas (`0x80dfd7f4` y `0x80dfd844`, 72 y 70 bytes), cada una con un valor "comodín" que hace que la comparación dé verdadero inmediatamente sin comparar nada: `0xff00` en una, `0xfe` en la otra. Más abajo cuento cómo confirmé esto con ejecución real, no solo con lectura de código.

### el bucle de las diecinueve entradas, instrucción a instrucción, y una contradicción que dejo sin resolver

El chequeo de límites antes de acceder al array no protege, esta vez, una suma puntero+longitud como en el resto del documento: protege la propia multiplicación índice por stride, antes de usarla para indexar:

```asm
80dfe308  smmul   r0, r4, sl        ; bits altos de (indice * stride) con signo
80dfe30c  lsls    r1, r4, #2        ; bits bajos: indice*4, via shift
80dfe30e  cmp.w   r0, r1, asr #31   ; compara los bits altos contra el signo extendido de los bajos
80dfe312  mov.w   r0, #0
80dfe316  add.w   r1, r6, r4, lsl #2 ; puntero candidato = base + indice*4
80dfe31a  it      ne
80dfe31c  movne   r0, #1             ; r0=1 si la multiplicacion se salio de rango de 32 bits
80dfe31e  cmp     r1, r6
80dfe320  blo.w   0x80dfe58c         ; si el puntero resultante dio la vuelta -> TRAP
80dfe324  cmp     r0, #0
80dfe326  bne.w   0x80dfe58c         ; si el flag de overflow de la multiplicacion estaba activo -> TRAP
80dfe32a  ldr.w   fp, [r6, r4, lsl #2] ; SOLO AHORA se accede al array
```

`smmul` calcula los 32 bits altos de un producto con signo; compararlo contra el signo extendido (`asr #31`) de los bits bajos es la forma estándar de detectar si un `int32 * int32` se salió de rango antes de usarlo. Dos condiciones de fallo distintas (overflow de la multiplicación, wraparound del puntero ya sumado) convergen en el mismo destino, y ese destino, confirmado en el volcado, es otra vez una instrucción `trap` real.

Las dos llamadas virtuales del cuerpo del bucle:

```asm
80dfe348  ldr.w   r2, [fp, #0x44]   ; puntero a funcion leido directamente de fp+0x44
80dfe34c  mov     r1, sl
80dfe34e  blx     r2                ; (*fp->+0x44)(fp, sl)
80dfe350  ldr.w   r2, [fp, #0x4c]   ; segundo puntero a funcion, fp+0x4c
80dfe35a  blx     r2                ; (*fp->+0x4c)(fp, &buffer)
```

Y aquí hay algo que no cuadra con lo que diseccioné a mano más arriba, y lo dejo escrito tal cual en vez de forzar que encaje: en el volcado del descriptor de 96 bytes de [§3.8](../paper/sec3/sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md), los offsets `+0x44` y `+0x4c` **no eran punteros a función**: `+0x44` era un entero puesto a cero y `+0x4c` apuntaba al descriptor de tipo ("uint32"). Aquí el código los trata como punteros a función reales y los invoca. Las dos lecturas no pueden ser ciertas del mismo struct a la vez. La explicación más consistente que tengo, sin confirmar del todo: `fp` en este bucle no apunta al mismo struct de 96 bytes que diseccioné antes, apunta a una estructura distinta, con ese descriptor embebido o referenciado en otro punto, cuyo layout completo no mapeé. Prefiero dejar la contradicción visible a ajustar uno de los dos análisis para que parezcan coherentes sin estar seguro.

Una de las comparaciones especiales contra un puntero fijo, resuelta:

```asm
80dfe37c  ldr  r0, [pc, #0x224]   ; literal: 0x6dda
80dfe37e  add  r0, pc             ; r0 = 0x80e0515c
80dfe380  ldr  r0, [r0]           ; r0 = *(0x80e0515c) = 0x80e054d0
80dfe382  cmp  fp, r0             ; compara el puntero de la entrada actual contra ese valor fijo
80dfe384  beq  0x80dfe41c         ; rama especial si coincide
```

`0x80e054d0` reaparece más adelante en la misma función, resuelto desde un literal pool distinto: dos puntos de código comprobando la misma propiedad concreta. Confirma, a nivel de instrucción, lo que ya se veía en el pseudo-C: hay trato especial por dirección fija para al menos esa propiedad, conviviendo con el parsing genérico por tipo de la otra función.

### el certificado que el código sí lee, no solo contiene

Esto es, para mí, el punto más sólido de todo el trabajo sobre `AppleImage4`. Había extraído y validado cuatro certificados X.509 completos de `__TEXT,__const`: localización por cabecera ASN.1 `30 82`, extracción por longitud DER exacta, validación con `openssl x509`:

```
$ openssl x509 -inform DER -in cand_d24.der -noout -subject -dates
subject=C=US, O=Apple Inc., OU=Apple Certification Authority, CN=Apple Root CA
notBefore=Apr 25 21:40:36 2006 GMT
notAfter=Feb  9 21:40:36 2035 GMT
```

Tres de ellos son las CAs de producción de siempre: Apple Root CA, Secure Boot Root CA G2, Secure Boot Root CA G3. La cuarta es la que importa:

```
$ openssl x509 -inform DER -in cand_1780.der -noout -subject -dates
subject=CN=img4 test secp256r1 Root Certificate Authority, O=Apple, Inc., ST=California
notBefore=Aug 27 04:19:40 2015 GMT
notAfter=Aug 24 04:19:40 2025 GMT
```

Autofirmada, nombrada literalmente "test", con diez años de validez, embebida en un binario marcado `RELEASE` (no `DEBUG`, no `DEVELOPMENT`) que se compiló en agosto de 2018 y se distribuyó a dispositivos de usuarios finales reales desde entonces. En el momento de compilación todavía le quedaban siete años de validez por delante.

Hasta ahí, era una curiosidad sin confirmar si el código la usaba de verdad o si era un artefacto muerto del linker. Localicé la estructura interna de la tabla de certificados: son pares `{puntero_inicio, puntero_fin}`, no `{puntero, longitud}`, y lo verifiqué restando ambas direcciones para los cuatro certificados y comparando contra el tamaño real del DER validado por `openssl`: coincide en los cuatro casos con un margen de uno o dos bytes, consistente con padding de alineación. Y después, al decompilar más tarde con Ghidra otra función (`0x80e0165c`, 672 bytes), encontré el código que resuelve ese par exacto de punteros. Coincide byte a byte con el par `{inicio, fin}` del certificado "Secure Boot Root CA", y opera sobre él. No es dato muerto. Se lee.

Instrucción a instrucción, la resolución es esta:

```asm
80e0168c  ldr   r0, [pc, #0x26c]   ; literal: 0x3a3e
80e01690  ldr   r3, [pc, #0x26c]   ; literal: 0x3a36
80e01696  add   r0, pc            ; r0 = 0x80e050d8
80e0169a  add   r3, pc            ; r3 = 0x80e050d4
80e0169e  ldr   r0, [r0]          ; r0 = *(0x80e050d8) = 0x80e0370c  (fin del cert)
80e016a2  ldr   r3, [r3]          ; r3 = *(0x80e050d4) = 0x80e0324c  (inicio del cert)
80e016a6  ldr   r0, [r0]          ; r0 = *(0x80e0370c) = 0x4bf
```

`0x80e050d4`/`0x80e050d8` son dos slots consecutivos de `__DATA,__nl_symbol_ptr`, parte de la misma tabla de cuatro pares catalogada arriba. Los valores en `r3` y el primer `r0` coinciden exactos con el par ya validado del "Secure Boot Root CA". El tercer `ldr r0,[r0]` va un paso más allá de lo que esperaba: deja de resolver punteros y empieza a leer el contenido de 4 bytes que hay justo después del blob del certificado en memoria (`0x4bf`). No determiné qué campo es ese entero concreto: lo dejo como observación abierta, no como hallazgo cerrado.

Con el par ya resuelto, la función entra en un bucle de tres iteraciones, y al final de cada una hace un chequeo de igualdad con un patrón de compilador que vale la pena reconocer si se topa con él en otro sitio:

```asm
80e017d2  eor  r1, r1, #0x20000000
80e017d6  eor  r0, r0, #0x11
80e017da  orrs r0, r1
80e017dc  bne  <error>
```

Es "ambos campos deben coincidir exactamente", comprimido en tres instrucciones: XOR cada uno contra el valor esperado (el resultado es cero solo si coinciden), OR de los dos resultados, y la rama de error si el OR no da cero. Más abajo se repite el mismo patrón contra `0x10`/`0x20000000`: dos variantes de tag que difieren en un bit, consistentes con los dos componentes `INTEGER` de una `SEQUENCE {r, s}` de firma ECDSA, donde el bit de signo del DER puede forzar un tag ligeramente distinto según el valor.

Lo que no he demostrado, y es la pregunta que dejo abierta en vez de responder con una suposición: si esa CA de test en concreto es aceptada por el firmware en un dispositivo en estado de producción real, o si solo es alcanzable con el fusible de hardware del chip en modo no-producción. Lo intenté tres veces, cada vez más a fondo. La última, escaneando las casi 20KB completas de `__TEXT,__text` con `capstone` (no una función, todo el código del binario) buscando cualquier instrucción que resuelva la dirección exacta de los descriptores de `certificate-production-status` o `effective-production-status-ap`. Cero coincidencias. No hay código en este binario que cargue esas dos direcciones directamente por literal, en ningún punto, y eso sí lo probé de forma exhaustiva sobre el binario completo, no por falta de tiempo. Pero tengo que corregirme a mí mismo aquí, con la misma honestidad de siempre: esa búsqueda solo detecta acceso por dirección fija, y páginas atrás yo mismo documenté que el recorrido dominante de la tabla de diecinueve propiedades es genérico (por índice calculado, no por dirección literal de cada propiedad), con un dispatcher aparte que decide el comportamiento según el tipo declarado (bool/uint32/etc.), no por nombre de propiedad. Si `certificate-production-status` y `effective-production-status-ap` se leen por ese camino genérico (lo más probable, tratándose de dos flags simples), mi búsqueda de direcciones literales nunca las iba a encontrar, estén donde estén. No puedo decir "vive fuera de este archivo": lo honesto es decir que, si vive aquí, vive exactamente en el mecanismo genérico que ya describí, y mi método de búsqueda no era el adecuado para encontrarla ahí.

Si en algún momento esto se convierte en algo confirmado y explotable, el camino correcto es reportarlo a [Apple Security Bounty](https://security.apple.com/bounty/) respetando divulgación coordinada, no publicarlo en ningún sitio como prueba de concepto funcional. Lo dejo escrito aquí para que quede constancia de esa intención antes de que llegue a hacer falta.

### saliendo de lo estático: emulando el código de verdad con unicorn

Todo lo anterior es análisis estático: lectura de bytes, desensamblado, decompilación. No tengo el reloj conectado a esta máquina y no lo voy a tener: pairea con iPhone, no con Mac, y no hay jailbreak para esta versión. Eso no es negociable y lo dejo dicho una vez más para que quede claro qué tipo de "dinámico" sigue.

Lo que sí es ejecutable sin el dispositivo físico es el código máquina que ya tengo extraído, de verdad, instrucción por instrucción, en un emulador. Monté un entorno con `unicorn-engine`: mapeo en memoria emulada el `__TEXT` y el `__DATA` reales de `image4_50.bin` en sus direcciones verdaderas, inicializo pila y registros, y dejo correr el Thumb-2 real con hooks en dos direcciones concretas para observar hasta dónde llega la ejecución.

El objetivo fue cerrar una pregunta que había quedado abierta en el análisis estático de [§3.8](../paper/sec3/sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md): los dos valores "comodín" (`0xff00` y `0xfe`) de las funciones comparadoras `0x80dfd7f4`/`0x80dfd844`: ¿de verdad hacen que la comparación se dé por buena sin tocar nada más, o solo lo parecía leyendo el salto condicional? Ejecutando el código real con distintos valores de entrada:

```
=== 0x80dfd7f4 (comodin esperado: 0xff00) ===
  value=0xff00 -> r0_final=0x0     salto_a_comparacion_real=False
  value=0x1234 -> r0_final=0xaaaa  salto_a_comparacion_real=True
  value=0x0    -> r0_final=0xaaaa  salto_a_comparacion_real=True

=== 0x80dfd844 (comodin esperado: 0xfe) ===
  value=0xfe   -> r0_final=0x0     salto_a_comparacion_real=False
  value=0x1234 -> r0_final=0xaaaa  salto_a_comparacion_real=True
```

(`0xaaaa` es un marcador que puse en el hook de la dirección `0x80dfd8d4`, la comparación genérica real, para confirmar, sin ambigüedad, que el PC de la emulación llegó físicamente hasta ahí.)

Confirmado con ejecución real, no con lectura de opcode: ambos valores son centinelas de "coincide con cualquier cosa". Cuando el valor de una propiedad del manifiesto es exactamente ese centinela, la comparación se da por buena sin que el PC real pase nunca por la lógica de comparación genuina. Sigue sin determinarse para qué propiedad concreta se usa esto en la práctica (no rastreé qué descriptor de los diecinueve invoca a cada una de las dos funciones), pero el mecanismo en sí ya no es una inferencia de lectura de código. Se ejecutó.

### lo que se intentó y no salió

La llamada virtual del offset `+0x88` en la función de entrada (qué clase C++ concreta la implementa) la intenté aislar cinco veces en total, con tres técnicas distintas y dos herramientas distintas. Buscar la dirección de la función de entrada como entrada de una vtable estática: nada. Buscar la racha más larga de punteros consecutivos hacia código en `__DATA,__const`: encontré 227 entradas seguidas, pero es demasiado grande para ser una sola vtable: son varias clases distintas fusionadas por el enlazador, sin forma de separar cuál es cuál sin más contexto. Buscar referencias al nombre de clase: cero, porque ese string solo se usa en el `Info.plist`, no desde código C++. Repetí todo esto después de decompilar con Ghidra los dos constructores reales de `OSMetaClass` (lo cual sí dio las dos clases registradas), con la esperanza de que eso diera una pista nueva: mismo resultado. El objeto que recibe esa llamada se construye en otra parte del sistema, fuera de este binario, y no hay forma de rastrear eso sin tocar código de usuario o de otro kext que lo instancie. No es una limitación de herramienta: Ghidra decompila perfectamente todo lo que se le pide. Es un límite real de lo que hay dentro de este archivo concreto.

Planteé, en un momento del análisis, que tres funciones medianas parseaban una estructura CMS `SignerInfo`. Al investigar más a fondo quién las llamaba, la hipótesis no se sostuvo: este binario valida manifiestos IMG4, no estructuras CMS: eso es trabajo exclusivo de CoreTrust. Encontré además que una de las tres funciones ni siquiera es independiente (es la segunda mitad de otra, partida por el compilador en un salto de cola) y que ninguna de las dos tiene un sitio de llamada directo localizable en todo el binario: solo son alcanzables por una vtable construida en tiempo de ejecución, el mismo límite de arriba otra vez. Sustituí la hipótesis por una más acotada (que esas funciones validan el campo de tipo `crypto-hash-method` del propio manifiesto IMG4), que tampoco logré confirmar del todo. Lo reporto como no confirmado tras dos intentos, en vez de quedarme con la primera explicación que sonaba razonable.

Dando un paso atrás: lo que AppleImage4 hace, en el fondo, es comprobar (ya dentro del kernel, no solo en el bootloader donde el soporte IMG4 existe desde 2017) el manifiesto firmado que autoriza qué imagen de firmware o de arranque puede cargarse, contrastando propiedades concretas del chip (`chip-epoch`, `board-id`, `ecid`) y del estado de seguridad (`certificate-production-status`, `effective-security-mode-ap`) contra ese manifiesto antes de aceptar nada. La política de qué propiedad significa qué es, en su mayor parte, dirigida por datos: una tabla de entradas de 96 bytes con siete punteros de validación compartidos por casi toda propiedad, más un octavo específico según el tipo declarado. Aunque al menos cuatro propiedades, incluido el digest de 20 bytes del `boot-manifest-hash`, reciben trato especial hardcodeado dentro de esa misma tabla, no puramente genérico. Lo que llama él, confirmado por grafo de llamadas, es `AppleMobileApNonce` (el anti-replay) y `corecrypto` (el hashing del manifiesto); quién lo llama a él desde arriba sigue siendo la pregunta que no pude cerrar.
