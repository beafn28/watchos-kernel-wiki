### 3.0 Resolución temporal de tres puntos (actualización: se añadió un punto intermedio)

Se incorporó un tercer firmware para acotar mejor la ventana temporal: **watchOS 5.0** (build 16R364, sept. 2018, SHA-256 `7e8fa49a843dd78b7fb9af8adecf58358a7fe64b3a2d97e01c3888a583afbc0d`, 158 kexts catalogados por `CFBundleIdentifier` único — misma metodología que la cifra autoritativa de 162 para 6.3 —, XNU `4903.204.3.0.0`).

**Resultado clave: `CoreTrust` y `AppleImage4` ya estaban presentes en watchOS 5.0 (sept. 2018)** — es decir, la ventana real de su introducción es **jul-2017 → sep-2018**, no 2018→2020 como sugeriría comparar solo los dos extremos. Esto es más preciso que el dato inicial de dos puntos y corrige la cronología.

| Fase | Periodo | Cambios principales |
|---|---|---|
| **Fase 1** (el salto grande) | jul-2017 → sep-2018 | +`CoreTrust`, +`AppleImage4`, +`AppleARMPMU`, +`AppleSMC`; poda de 11 drivers de banda base/USB legado (de los 15 drivers eliminados en total documentados en [§3.2](/paper/sec3/sec3-005-3-2-poda-de-superficie-de-ataque-drivers-eliminados.md), los otros 4 — GPU/audio/I-O inalámbrico — se eliminan más tarde, en la Fase 2) |
| **Fase 2** (incremental) | sep-2018 → dic-2020 | +`driver.watchdog`, +`CoreAnalyticsFamily`, +`AppleEmbeddedAudioLibs`; −`IOAcceleratorFamily` (v1), −`usb.AppleUSBHostUserClient` |

**Dato adicional confirmado:** el segmento `__BOOTDATA` del kernel ya está presente en watchOS 5.0 con idéntico tamaño (0x18000) al de 6.3 — pertenece también a la Fase 1 (2017→2018), no a la Fase 2.
