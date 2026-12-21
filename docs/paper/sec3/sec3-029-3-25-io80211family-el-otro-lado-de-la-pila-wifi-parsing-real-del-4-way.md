### 3.25 `IO80211Family`: parsing real del 4-way handshake WPA, con checks presentes

`com.apple.iokit.IO80211Family` (`IO80211-615.3`, `0x8091f000`, 929.792 B) complementa a `AppleBCMWLANCore` ([§3.22](sec3-026-3-22-applebcmwlancore-el-kext-mas-grande-del-catalogo-auditado-por-mue.md)).

#### Parsing del 4-way handshake WPA

No es solo clases base compartidas: confirma parsing real del **4-way handshake WPA**, con mensajes de error explícitos que delatan comprobaciones de longitud reales en el código (`process1of2: aes_unwrap failed`, `process1of2: GTK in GTK IE too long (%d)`, `process1of2: encrypted key data too large (%d)`, `process1of2: No GTK IE in group key message 1`). Es históricamente una de las zonas de mayor sensibilidad de cualquier stack WiFi, próxima a la clase de vulnerabilidad KRACK. Los mensajes indican que el check existe y se dispara, no que esté ausente; no se decompiló la función real para confirmar que el camino de error se alcanza en todos los casos.

#### UserClients y bounds-checks

También confirma dos `UserClient` reales con entitlement gate explícito (`IO80211AsyncEventUserClient`, `IO80211P2PDaemonUserClient`), y un patrón de bounds-check sistemático (`"buf overflow! %s %u"`) repetido en 6 ubicaciones distintas del mismo archivo fuente de serialización IOCTL.

Conteo trap-on-overflow: 4, notablemente más bajo que CoreTrust (9) o AppleImage4 (27), consistente con un kext que confía más en comprobaciones de longitud explícitas en C++ que en el patrón fail-fast de abort. Sin hallazgo de vulnerabilidad confirmada.

**Cómo funciona internamente:** `IO80211Family` es el framework IOKit genérico de 802.11 del sistema: la capa que media entre el driver de chip/firmware (`AppleBCMWLANCore`) y userspace, y la que implementa el protocolo de autenticación WPA en sí (el 4-way handshake), no solo el procesamiento de tramas crudas del aire. Confirma por string el parsing real de los cuatro mensajes del handshake (`process1of2`, `aes_unwrap`, validación de longitud de GTK IE) y expone dos `UserClient` gateados por entitlement (`IO80211AsyncEventUserClient`, `IO80211P2PDaemonUserClient`) hacia los daemons WiFi de userspace, con un patrón de bounds-check repetido en 6 puntos de la serialización IOCTL. Encaja como la contraparte de más alto nivel de `AppleBCMWLANCore` ([§3.22](sec3-026-3-22-applebcmwlancore-el-kext-mas-grande-del-catalogo-auditado-por-mue.md)): mientras ese kext maneja el chip/firmware y el parsing de tramas 802.11 crudas, `IO80211Family` maneja el protocolo de sesión WPA y la superficie hacia los procesos de userspace que consumen la conexión WiFi ya establecida.
