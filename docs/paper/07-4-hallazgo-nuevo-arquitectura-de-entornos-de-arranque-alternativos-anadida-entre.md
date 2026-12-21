## 4. Arquitectura de entornos de arranque alternativos (añadida entre 2017 y 2020)

El nodo `osenvironments` del DeviceTree **no existe en absoluto en watchOS 3.2.3**. En watchOS 6.3 define tres entornos de arranque alternativos, cada uno con su propia política de seguridad, verificado con el parser `ipsw dtree`:

| Propiedad | Recovery | Diagnostics | Ramdisk de restauración |
|---|---|---|---|
| `ephemeral-storage` | 1 | 1 | 1 |
| `protected-data-access` | **0** | **0** | **0** |
| `sepfw-load-at-boot` | 0 | (no definida) | 0 |
| `amfi-allows-trust-cache-load` | **1** | — | — |
| `disable-av-content-protection` | 1 | — | — |
| `use-recovery-securityd` | 1 | — | — |
| `disable-transport-rm` | — | 1 | — |

**Lectura con fundamento, sin sobreclaim:**
- `protected-data-access=0` en los tres entornos: la protección de datos por clases está desactivada en todo modo de arranque alternativo, esperable por diseño (hace falta para restaurar/diagnosticar sin credenciales de usuario), pero ahora cuantificado con evidencia directa.
- `amfi-allows-trust-cache-load=1` **solo en Recovery**: mecanismo del mismo tipo que se ha abusado en cadenas de jailbreak conocidas de iOS/iPadOS (carga de trust cache no autorizada). **No se ha probado que sea explotable en este dispositivo/versión**: se documenta como mecanismo presente, no como vulnerabilidad confirmada.
- En `/chosen` (entorno normal): `sepfw-load-at-boot=1`: comportamiento esperado, el SEP se carga normalmente fuera de los entornos alternativos.

**Pista de investigación futura explícita:** auditar en qué condiciones de hardware (DFU, combinaciones de botones) se alcanza cada uno de estos tres entornos, y si `amfi-allows-trust-cache-load` en Recovery es alcanzable sin las claves de firma de Apple.

#### Intento de acotar la ventana con un IPSW restore intermedio

Al intentar acotar la ventana con un IPSW restore intermedio, el resultado es negativo real, no de herramienta: el dato no existe archivado en ningún sitio. Se buscó sistemáticamente (vía el catálogo local de AppleDB que usa `ipsw`, más verificación cruzada en `ipsw.me`/`theapplewiki.com`) cualquier IPSW restore completo de `Watch2,3` entre watchOS 4.0 y 6.3. **Conclusión: no existe ninguno.**

En toda la generación de chips S1/S1P/S2 solo hay 3 restore IPSWs archivados públicamente en total: uno de `Watch1,1`/`Watch1,2` (Series 0, chip S1, julio 2018) y dos copias de la misma build 6.3/17U208 para `Watch2,3`/`Watch2,4` (la ya usada en toda la investigación). Apple nunca publicó restore IPSWs independientes para el Apple Watch. Las actualizaciones se distribuyen casi exclusivamente vía OTA desde el Watch app del iPhone emparejado, y los pocos `.ipsw` archivados son volcados puntuales de coleccionistas, no un catálogo sistemático como el de iPhone/iPad.

Como dato cruzado débil (SoC distinto, Series 0 no Series 2, no concluyente para este dispositivo pero consistente con la ventana ya documentada): el único restore disponible de esa era (`Watch1,1` 4.3.2, julio 2018) **tampoco tiene el nodo `osenvironments`** en su DeviceTree.

**La ventana para `Watch2,3` queda exactamente donde estaba**: sept-2017→sept-2018 (sin dato verificable por ser todo OTA) → dic-2020 (6.3, confirmado). Cerrada como límite real de archivo público, no de método.
