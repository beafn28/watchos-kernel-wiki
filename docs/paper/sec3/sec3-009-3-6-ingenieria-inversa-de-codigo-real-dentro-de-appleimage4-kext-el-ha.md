### 3.6 Ingeniería inversa de código real: dentro de `AppleImage4.kext` — el hallazgo más fuerte de la sesión

Mismo método que [§3.5](/paper/sec3/sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md) (localizar `_PrelinkExecutableLoadAddr`/`Size` en el plist — aquí usando `IDREF` que hubo que resolver de vuelta a su `ID` original, otro gotcha del mismo formato —, traducir a offset de fichero, volcar con `dd`, confirmar `feedface`/Mach-O válido). `AppleImage4` (`0x80dfd000`, `0xd000` bytes) resultó dar más información explotable que CoreTrust.

**Hallazgo 1 — fecha y build exactos de compilación, en claro:**

```
Darwin Image4 Validation Extension Version 1.0.0: Tue Aug 14 22:19:21 PDT 2018;
root:AppleImage4-1.200.18~664/AppleImage4/RELEASE_ARMV7K
```

Esto fija la compilación a **mediados de agosto de 2018**, dentro de la ventana de 6 meses (marzo-septiembre 2018) que el diff de kexts (§3) ya había acotado para la introducción de este componente — ahora con una fecha de compilación real, no solo "en algún punto entre dos builds".

![la función de entrada real de `AppleImage4.kext` en Ghidra, con la cadena de versión y fecha de build en claro](/assets/img/ghidra_real_image4_entry.png)

**Hallazgo 2 — el esquema completo de propiedades del manifiesto IMG4 que esta build valida, en texto plano:**

```
chip epoch / chip-epoch · chip id / chip-id · board id / board-id
ecid / unique-chip-id · security domain / security-domain
certificate production status / certificate-production-status
certificate security mode / certificate-security-mode
mix-n-match policy / mix-n-match-prevention-status
boot manifest hash / boot-manifest-hash
ap nonce hash / com.apple.System.boot-nonce
demote production status · demote security mode
effective production status / effective-production-status-ap
effective security mode / effective-security-mode-ap
read ap nonce from memory
x86 use global signing / xugs
```

Dos cosas llamativas para la charla: (a) **`AppleImage4UserClient`** aparece como string — es decir, hay una interfaz `IOUserClient` real expuesta desde este kext hacia espacio de usuario (superficie de ataque concreta y con precedente: interfaces de validación IMG4 vía `IOConnectCallMethod` han sido el vector de research de jailbreak en otras plataformas Apple); (b) la propiedad **`x86 use global signing`/`xugs`** no tiene ningún sentido en un Apple Watch (CPU ARM) — es la prueba de que este kext comparte código fuente/esquema de políticas con la rama x86 (Mac) de AppleImage4, un artefacto de codebase compartido entre plataformas que sobrevivió al compilar para watchOS.

**Actualización — `AppleImage4UserClient` ya no es solo un string, está confirmada por código como clase C++ real registrada en IOKit.** Usando Ghidra en modo headless (`analyzeHeadless`, decompilador real, instalado localmente vía Homebrew) se decompilaron los dos punteros de `__mod_init_func` (los constructores estáticos de C++ que corren al cargar el kext). Ambos resultaron ser llamadas al constructor `OSMetaClass::OSMetaClass(this, className, superClass, classSize)` — se resolvió manualmente cada argumento (instrucción a instrucción, con `capstone`, por errores del decompilador automático al resolver direcciones PIC):

| Constructor | Clase registrada | Tamaño de instancia | Superclase (`OSMetaClass*`, 4º argumento) |
|---|---|---|---|
| `0x80dfecc4` | `"AppleImage4"` | 88 bytes (`0x58`) | `0x804b373c` |
| `0x80dff518` | **`"AppleImage4UserClient"`** | **128 bytes (`0x80`)** | `0x804b3c54` |

**Dato adicional, resuelto en una pasada posterior:** se resolvió el cuarto argumento del constructor (el puntero `OSMetaClass*` de la superclase) para ambas clases, con el mismo método de doble indirección PIC. Son dos direcciones **distintas**, y ambas caen dentro del rango `__DATA` del kernel base (no de otro kext prelinkado, confirmado contra el mapa de segmentos de §2) — consistente con que `IOService` e `IOUserClient` están compilados dentro del propio kernel en esta versión de XNU, no como kexts separados con su propio prelink. No se puede nombrar cuál es cuál sin símbolos del kernel base, pero confirma, con evidencia de código, que las dos clases heredan de bases distintas — razonable dado que una es la clase principal del driver y la otra su interfaz de usuario.

Esto confirma, con evidencia de código (no de string suelto), que `AppleImage4UserClient` es una **clase derivada real, con su propia vtable y su propio tamaño de instancia, registrada en el sistema de metaclases de IOKit** — es decir, instanciable y alcanzable desde espacio de usuario vía `IOServiceOpen`/`IOConnectCallMethod` si el matching de `IOKitPersonalities` lo expone (cosa que el fragmento de `Info.plist` ya citado en [§3.6](/paper/sec3/sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha.md) sugiere). Esto no se intentó invocar en esta sesión (sin el reloj conectado no hay forma de probarlo) y sigue sin ser una vulnerabilidad — es la superficie de ataque más concreta y mejor fundamentada de todo el paper para la demo práctica de la charla.

**Hallazgo 3 — grafo de llamadas real, resuelto automáticamente con `tool/resolve_stubs.py` y cruzado contra el mapa de direcciones de los 158 kexts del build:**

| Destino | Nº de stubs que apuntan ahí | Interpretación |
|---|---|---|
| Kernel XNU base (`__TEXT` fuera de `__PRELINK_TEXT`) | 24 | KPIs del kernel (`libkern`/`bsd`), llamada directa |
| `com.apple.kec.corecrypto` | 11 | Funciones hash (consistente con `sha1`/`sha2-384` en los strings — comparación de digests del manifiesto) |
| **`com.apple.driver.AppleMobileApNonce`** | **1** | **Confirma en código** — no solo por string — que AppleImage4 llama directamente al driver que gestiona el nonce anti-replay (`com.apple.System.boot-nonce`), el mecanismo que en el ecosistema iOS ha sido objetivo de manipulación de ApNonce en investigación de jailbreak. Es la primera vez en esta sesión que se confirma por grafo de llamadas una relación kext-a-kext de seguridad, no solo por `OSBundleLibraries` declarado. |

**Por qué este hallazgo pesa más que CoreTrust ([§3.5](/paper/sec3/sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md)):** aquí no hay solo código y strings sueltas — hay (a) fecha de compilación real que afina la cronología del paper, (b) una superficie `IOUserClient` nombrada explícitamente y sin explorar, y (c) una arista de grafo de llamadas verificada entre dos kexts de seguridad distintos (Image4 → ApNonce), que es exactamente el tipo de relación que una charla ofensiva quiere mostrar con evidencia, no con diagrama especulativo.
