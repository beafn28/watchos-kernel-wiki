### 3.33 Triage de los kexts sin pista clara por nombre: dos candidatos salen a la superficie

De los ~10 kexts de categoría (f) del triage original ("sin pista clara por nombre"), se extrajeron y analizaron por strings estos 10:

- `IOImageLoader`: verificación de integridad de imágenes por digest.
- `RTBuddy-294.100.7`: framework de comunicación con coprocesadores/IOP remotos.
- `corecapture`: logging/diagnóstico interno.
- `IOSlaveProcessor`: framework genérico de gestión de coprocesador, sin pista clara incluso tras extracción.
- `ASPSupportNodes`/`AppleStorageProcessorNodes-273`: firmware del procesador de almacenamiento NAND.
- `AppleOsmiumHIDEventService`: driver HID de bajo nivel, posiblemente Digital Crown, sin confirmar.
- `ApplePlatinumDevice`: sensor óptico/IR adicional al ya reversado `OpticalMultisensor`.
- `AppleDiagnosticDataAccessReadOnly`: acceso de solo lectura a datos de diagnóstico.
- `AppleDockChannel`: bus de comunicación de bajo nivel.
- `IOSkywalkFamily-112.100.10`: framework de networking moderno de Apple.

Ninguno de estos 10 presenta relevancia de seguridad más allá de lo ya cubierto en otras secciones.

**Dos candidatos sí destacan.** `AppleAstrisGpioProbe` resultó ser una **sonda de depuración JTAG/SWD** (`JtagSRST`, `function-aod_swdio`/`swclk`), gateada por un **"SecureRoot check"** explícito y un boot-arg `allow_swd_updates`: el propio código señala sus puntos de riesgo con strings de advertencia (`"can lead to out of bounds access"`, `"can cause buffer overflow"`). Candidato para reversing más profundo de su `externalMethod` real, no explorado aún.

`AppleSSE` (`AppleSSE-181.100.7`) fue el hallazgo más relevante e inesperado: su `UserClient` maneja una estructura `sse_command_t` con cabecera mágica `'SSEc'` y campos `apSepScores`/`apSepScoresSignature` (puntuaciones **firmadas por el SEP**), `hostChallenge`/`cardChallenge`/`cardCryptogram`, `nonce`, `seid`: terminología de challenge-response tipo EMV/tarjeta inteligente, gateado por `com.apple.private.applesse.allow` e `isInternalBuild()`.

Dado que la búsqueda anterior del kext de NFC/Apple Pay (`AppleStockholmControl`, [§3.30](sec3-034-3-30-nfc-apple-pay-el-chip-stockholm-y-el-mismo-patron-de-shim-ya-conf.md)) resultó ser solo un shim de energía sin lógica de pagos, `AppleSSE` podría ser precisamente la pieza de lógica de Secure Element que faltaba. Confirmado con un reversing profundo dedicado en [§3.34](sec3-038-3-34-applesse-a-fondo-no-es-apple-pay-pero-es-autenticacion-real-de-se.md).
