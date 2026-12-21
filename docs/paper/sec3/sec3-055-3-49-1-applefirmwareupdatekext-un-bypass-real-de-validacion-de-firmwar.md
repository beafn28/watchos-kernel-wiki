### 3.49.1 `AppleFirmwareUpdateKext`: un bypass real de validación de firmware vía boot-arg, gateado y sin confirmar en producción

El último de los 10 candidatos priorizados en recibir reversing real. `AppleFirmwareUpdateKext` (`0x8078c000`, 49.152 B) expone `AppleFirmwareUpdateUserClient`, gateada por el entitlement `com.apple.afu.userclientaccess` más un chequeo explícito de privilegio de tarea (`"%s Task  not privileged"`). El camino normal de validación, confirmado por strings reales (`AppleFirmwareDecodeImage4`, `validateImage4`, `performCustomValidation`), invoca la cadena completa de Image4 (`Img4DecodeInit`/`PayloadExists`/`GetPayloadType`/`CopyPayloadDigest`/`ManifestExists`/`CopyManifestDigest`/`PerformTrustEvaluatation`/`GetPayload`) y compara contra las propiedades reales de `/chosen` del dispositivo (`unique-chip-id`, `chip-id`, `board-id`, `chip-epoch`, `security-domain`, `certificate-production-status`, `certificate-security-mode`, `effective-production-status-ap`, `mix-n-match-prevention-status`, `boot-manifest-hash`), rechazando explícitamente payloads cifrados.

**Hallazgo real: existe un camino de código que, una vez satisfechas sus dos condiciones de entrada (`param_2 == 1` y el boot-arg `skipFWValidation` presente), omite por completo esa validación sin ningún sub-chequeo adicional.** Qué fija `param_2` (si es alcanzable por un atacante o es un valor de control interno fijo en la ruta de llamada normal) no se investigó: el hallazgo se limita a confirmar que, dadas esas dos condiciones, el bypass es real e incondicional dentro de esa rama, no a la alcanzabilidad real de la precondición `param_2 == 1`. Decompilada la función central (`FUN_8078d3c4`, confirmada por xref real de Ghidra a los strings `skipFWValidation`/`Boot-arg present, skipping firmware validation`, no solo por coincidencia textual):

```c
undefined4 FUN_8078d3c4(int *param_1,int param_2)
{
  local_1c = 0;
  PE_parse_boot_argn_like(&local_1c, 4);           // boot-arg "skipFWValidation"
  if ((param_2 == 1) && (local_1c != 0)) {
      IOLog("Boot-arg present, skipping firmware validation");
      *(char *)((int)param_1 + 0x93) = 1;           // flag: validación OMITIDA
      *(param_1 + 0x25) = 0;
      return 0;                                      // éxito SIN validar nada
  }
  ...
}
```

Si el boot-arg `skipFWValidation` está presente, la función devuelve éxito sin invocar ninguna de las comprobaciones de Image4 descritas arriba. También existe, por diseño documentado explícitamente en texto (no un descuido), una ruta paralela sin firma en absoluto: `loadFDRData` (calibración de hardware, no código ejecutable), `"Only non signed FDR data supported"`, gateada solo por presencia de clase/callback registrados, nunca criptográficamente.

**Matización honesta de impacto, siguiendo el compromiso de §0 de no sobreclamar:** este es código real y verificado, no un artefacto de decompilación. Pero **no se confirmó si el boot-arg `skipFWValidation` sobrevive al filtrado de boot-args que iBoot/AMFI aplican en un dispositivo de producción con fusing retail** (sin jailbreak, como el de este usuario): esa verificación requeriría acceso al propio iBoot/AMFI de este build, fuera del alcance de este kext aislado. Es exactamente el mismo tipo de pregunta abierta que la ya documentada para el bypass de JTAG de `AppleAstrisGpioProbe` ([§3.37](sec3-041-3-37-appleastrisgpioprobe-una-anomalia-estructural-real-en-la-logica-d.md)): el mecanismo de bypass está confirmado por código real, pero su explotabilidad real en un dispositivo de producción (frente a uno con `boot-arg` habilitado en fábrica/depuración) no está verificada. Además, la `UserClient` que expone esta ruta exige el entitlement privado `com.apple.afu.userclientaccess`, que no tienen apps de terceros: no es alcanzable desde una app normal sin ese entitlement. **No se reporta como RCE demostrada: es un mecanismo de bypass de validación documentado con evidencia de código, con su explotabilidad real sin confirmar, si llegara a confirmarse como accesible en producción, correspondería reportarlo a Apple Security Bounty antes de cualquier otra cosa, conforme al compromiso de §0.**

**Cómo funciona internamente:** El flujo normal pasa por `AppleFirmwareUpdateUserClient::loadFirmware`, que mapea el buffer de firmware del cliente, construye un descriptor interno, y llama a una función central que actúa como punto de decisión único: si no se dan las condiciones de bypass, dispatcha (vía un puntero de función guardado en un campo del propio objeto, no una tabla estática) hacia la cadena completa de validación Image4 (decodificación → comprobación de existencia de payload/manifiesto → evaluación de confianza → extracción del payload ya verificado), que además compara las propiedades del manifiesto contra los valores reales de `/chosen` del dispositivo antes de aceptar la imagen: el mismo tipo de anclaje de confianza por hardware que el resto de la cadena de arranque seguro. En paralelo existe `loadFDRData`, deliberadamente sin firma (diseño documentado explícitamente en el propio string de log, no un descuido), para datos de calibración de hardware que no son código ejecutable: gateada solo por que exista una clase/callback registrado para consumirla. El acceso exige el entitlement `com.apple.afu.userclientaccess` más un chequeo de privilegio de tarea, por lo que no es alcanzable desde una app de terceros sin ese entitlement; el consumidor real sería, presumiblemente, un daemon de sistema responsable de actualizar firmware de periféricos, aunque no se identificó cuál concretamente.

![la función real `FUN_8078d3c4` que comprueba `skipFWValidation` y retorna éxito sin validar nada si el boot-arg está presente](../../assets/img/ghidra_real_firmwareupdatekext_skipfwvalidation.png)

#### Cierre del pendiente de §3.49: tabla de `AppleMultitouchDeviceUserClient` y cierre de `AppleMultitouchTimestampSyncUC`

**Tabla real de 12 entradas localizada** en `0x8153e434`–`0x8153e554` (dirección base corregida a `0x8153e430`: el valor original tenía 4 bytes de desfase por el campo "target selector" inicial de cada entrada; no cambia ningún análisis de selector ya hecho, ambas lecturas indexan correctamente), stride de 24 bytes (como `FairPlayIOKitUserClient`). De los 12 selectores, 6 handlers decompilados:

- **Selector 0 y 3**: setters simples de estado interno.
- **Selector 1**: copia 520 bytes entre buffers tras validar explícitamente que ambos punteros sean no nulos (coincide con `structIn`/`structOut` de la tabla).
- **Selector 2**: misma forma que el 1, con un único puntero.
- **Selector 4**: sub-dispatcher interno con 10 casos propios, delegando a offsets de vtable distintos. El caso `0x11` es un toggle de habilitación/deshabilitación del parser de eventos táctiles: lee un único byte booleano de la entrada y despacha a una de dos llamadas de vtable fijas (`+0x64`/`+0x80`) según el valor, con logging real (`"[AppleMultitouchDeviceUserClient::issueDriverRequest] %s Parser"`). Sin chequeo de bounds porque no hace falta: no indexa array ni copia buffer.
- **Selectores 5 y 6**: getters triviales de constante (mismo patrón de "flags de capacidad" de `AppleImage4UserClient`, [§3.12](sec3-018-3-12-segunda-tanda-resolucion-del-oid-pendiente-los-14-llamadores-de-l.md)).

Los 6 decompilados: caso cerrado, sin vulnerabilidad.

**`AMDTimestampSyncMgr` no es un selector de esta tabla**: es una clase `UserClient` separada (`AppleMultitouchTimestampSyncUC`), con su propia tabla de dispatch no localizada en el análisis inicial. Sin hallazgo de vulnerabilidad confirmada en lo auditado.

**Confirmado que la tabla de `AppleMultitouchTimestampSyncUC` no existe: no es un pendiente, es un resultado negativo bien evidenciado.** Localizado su constructor `OSMetaClass` (`0x8153068c`, `size=0x80`, misma superclase `IOUserClient` que `AppleMultitouchDeviceUserClient`, confirmando que ambas son hermanas directas). Siguiendo el trampolín `alloc()` de la metaclase hasta la vtable real de la clase (`0x8153d818`), se comparó slot a slot (0-259) contra la vtable ya conocida de `AppleMultitouchDeviceUserClient` (`0x8153e058`): el slot 224 (`getTargetAndMethodForIndex`, el mecanismo legacy que sí usa `Device` en `0x81532794`) en `TimestampSyncUC` apunta fuera del binario, heredado del padre, sin override.

Un escaneo exhaustivo de las 227 funciones del `__text` (resolviendo todos los literales PC-relative Thumb-2) buscando el patrón `cmp r2,#N` + tabla indexada que identificó la tabla de `Device` solo encontró **una** instancia en todo el binario: la ya conocida, ninguna equivalente para `TimestampSyncUC`. Los tres overrides propios de `TimestampSyncUC` (slots 91, 92, 44) resultan ser lógica de ciclo de vida/matching con un objeto compañero guardado en `this+0x7c` (el servicio real `AMDTimestampSyncMgr`), no dispatch por selector.

**Conclusión: `AppleMultitouchTimestampSyncUC` no implementa ni `getTargetAndMethodForIndex` ni `externalMethod`/`IOExternalMethodDispatch` propios: es un proxy puro hacia `AMDTimestampSyncMgr`, sin superficie `IOConnectCallMethod` alcanzable.** Las validaciones de tamaño/versión de paquete ya documentadas pertenecen al manejador HID interno de `AMDTimestampSyncMgr`, no a esta clase: no son alcanzables desde userspace vía este `UserClient` en absoluto. Mismo método que localizó con éxito la tabla de `Device`, aplicado exhaustivamente, con resultado negativo reproducible: no un límite de herramienta.

![el constructor real de `AppleMultitouchTimestampSyncUC` (`0x8153068c`), con el string de la clase y la llamada a `OSMetaClass::OSMetaClass`](../../assets/img/ghidra_real_multitouch_timestampsync_ctor.png)
