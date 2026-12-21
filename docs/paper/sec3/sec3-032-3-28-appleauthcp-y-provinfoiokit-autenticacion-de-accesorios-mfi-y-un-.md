### 3.28 `AppleAuthCP` y `ProvInfoIOKit`: autenticación de accesorios MFi y un mecanismo de dispatch distinto a todos los vistos hasta ahora

#### `AppleAuthCP`: el coprocesador de autenticación de accesorios

**`AppleAuthCP`** (`0x8137b000`, 73.728 B), "CP" se confirma como "Co-Processor": es el chip de autenticación MFi/accesorios (Lightning y HSAID), no un chip de correaje como se podría suponer por el contexto del dispositivo. Confirma por string el protocolo clásico de autenticación de accesorio de Apple: comandos `kAuthCommandIDGetInfo`/`GetCertSN`/`GetCert`/`GetSignature`/`SetTrustStatus`, propiedades `AccessoryCertificate`, `AccessoryCertificateSerialNumber`, `DeviceNonce`, `AuthFullPass`/`AuthPassed`.

La variante `HSAID` ("Host-Side Accessory ID") tiene su propio flujo completo de challenge-response sobre un transporte IOKit separado. `AppleAuthCPUserClient` está gateado por el entitlement `com.apple.driver.AppleAuthCP.user-access`.

#### Dispatcher real y bcopy sin clamp en `GetSignature`

El handler real de `kAuthCommandIDGetSignature` es `FUN_8137c9bc` (confirmado por xref real desde sus 3 strings de error). El flujo: genera el challenge, lo envía al coprocesador vía vtable, valida explícitamente que se recibió algo (`if (longitud recibida == 0) bail "no data received"`, este chequeo sí existe), y luego obtiene la "Signature" devuelta.

El problema está en la copia: para transferir esa firma al buffer del llamador, la función obtiene la longitud dinámica del objeto de firma vía su propio vtable y la usa directamente como argumento de tamaño de un `bcopy`/`memcpy` externo (`dest=buffer del llamador, src=bytes de la firma, len=longitud dinámica`), **sin ninguna instrucción de comparación/clamp entre obtener esa longitud y la copia**. Dentro de esta función concreta, el tamaño de la firma que reporta el accesorio/coprocesador MFi controla cuántos bytes se escriben en el buffer del llamador, sin verificación local de capacidad máxima.

La tabla `IOExternalMethodDispatch[]` real de `AppleAuthCPUserClient` empieza en `0x813864a8` (un primer intento la había anclado en `0x813864bc`, un error de stride de una entrada, confirmado volcando los bytes crudos del binario). Con el ancla correcta, la **entry 0 real es `FUN_8137f5c0`**, no `FUN_8137f630`, que en realidad es la entry 1 y, por su firma (solo output variable, sin input), es mejor candidato a un comando tipo `GetCertSN`/`GetInfo` que a `GetSignature`.

`FUN_8137f5c0`, decompilada instrucción por instrucción: valida el mismo entitlement que `AppleAuthCPUserClient`, llama a `target->isInactive()` (confirmando que `target` es un `IOService` real), exige `structureInputSize ≤ 32` y **`structureOutputSize == 128` exacto** (no un máximo, un valor fijo obligatorio), y entonces hace una llamada real (no tail-call) a `target_vtable[0x344]`. Ese slot resuelve, comparando byte a byte el bloque de vtable embebido en el kext contra el `__ZTV9IOService` real y exportado del kernelcache completo (identidad confirmada desde `addPowerChild` hasta `powerChangeDone`), a **`FUN_8137c9bc`**: exactamente el bcopy sin clamp descrito arriba.

Dato aparte que vale la pena dejar escrito como lección metodológica: `target_vtable[0x358]` parecía en un primer análisis apuntar a `IOService::disableInterrupt`, de firma incompatible con el uso real. El slot correcto es `OSObject::release(int) const`: el error venía de no saltar la cabecera Itanium C++ ABI de 2 words (offset-to-top + RTTI) antes del array real de punteros de función. Con el offset correcto, `disableInterrupt` vive en `+0x21c`/`+0xaf0`, nunca en `+0x358`.

**Cadena completa confirmada**: `externalMethod` → tabla en `0x813864a8` → `FUN_8137f5c0` (entitlement + `isInactive` + tamaños de entrada/salida validados, salida fija de 128 bytes) → llamada real a `target_vtable[0x344]` = `FUN_8137c9bc`, pasando el buffer real del llamador (128 B) y un puntero al tamaño declarado → copia sin clamp usando la longitud que reporte el coprocesador MFi físico, nunca comparada contra esos 128 bytes en ningún punto visible.

**Veredicto: CANDIDATO REAL SIN EXPLOTAR.** No es confirmable como vulnerabilidad porque el valor que podría desbordar el buffer de 128 bytes del llamador (la longitud de "Signature") lo controla el coprocesador de autenticación MFi físico, no directamente un proceso en userspace: haría falta un accesorio MFi/HSAID malicioso o comprometido para ejercitarlo, no solo una llamada `IOConnectCallStructMethod` arbitraria. Sin dispositivo conectado para confirmar en runtime.

#### `ProvInfoIOKit`: generación de secretos de aprovisionamiento

**`ProvInfoIOKit`** (`0x81088000`, 61.440 B) expone generación de secretos de aprovisionamiento usando las claves de hardware fusionadas (GID/UID) vía `IOAESAccelerator`: un tercer consumidor confirmado del acelerador criptográfico, junto a `AppleMobileApNonce` ([§3.26](sec3-030-3-26-applemobileapnonce-se-cierra-el-circulo-del-apnonce-origen-hash-p.md)) y `EncryptedBlockStorage` ([§3.27](sec3-031-3-27-apfs-kext-y-encryptedblockstorage-se-cierra-la-cadena-de-cifrado-.md)).

Métodos reales confirmados: `generateSeed`/`generateInFieldSeed` (llaman a `IOAESAccelerator::performAES` con las claves `GID`/`UID` del SoC), `getEncryptedSeedSegment` (usa además `PIKDecryptWithFixedSharedKey`, clave fija embebida no identificada más allá del nombre), `encryptSUInfo`, `encryptWithWrappedKey`, y `exchangeWithHoover` (interactúa con un periférico externo vía `AppleSTDP2700`/`IOAVService`: sugiere un accesorio de pantalla externo, "Hoover", no identificado con más precisión).

Dato de arquitectura: el `UserClient` usa el patrón `getTargetAndMethodForIndex`, el mecanismo de dispatch de IOKit más antiguo, distinto del `IOExternalMethodDispatch` por tabla de structs de 20 bytes visto en todos los demás kexts de esta investigación (AppleImage4, tempsensor, FairPlay), con 6 selectores nombrados (`ucGenerateSeed`, `ucGenerateInFieldSeed`, `ucExchangeWithHoover`, `ucGetEncryptedSeedSegment`, `ucEncryptSUInfo`, `ucEncryptWithWrappedKey`), gateado por `com.apple.private.ProvInfoIOKitUserClient.access`.

Ningún hallazgo de vulnerabilidad en ninguno de los dos: ambos muestran validación de entitlement y de longitud de estructura de entrada citada explícitamente en los mensajes de error (`"bad input structure length"`), consistente con comprobaciones reales.

**Cómo funciona internamente:** `AppleAuthCP` resuelve la autenticación de accesorios MFi: el protocolo con el que el dispositivo verifica que un accesorio conectado (Lightning o HSAID) es legítimo, hablando con un coprocesador de autenticación dedicado ("CP" = Co-Processor) vía el protocolo clásico challenge-response de Apple (`GetCertSN`/`GetCert`/`GetSignature`/`SetTrustStatus`).

`ProvInfoIOKit`, en cambio, resuelve la generación de secretos de aprovisionamiento de fábrica/servicio técnico a partir de las claves de hardware fusionadas del SoC (GID/UID), usando el patrón de dispatch IOKit más antiguo (`getTargetAndMethodForIndex`) con 6 selectores nombrados, en vez de la tabla de structs vista en el resto de los kexts de este catálogo. Ambos están gateados por su propio entitlement dedicado.

En el sistema más amplio, `ProvInfoIOKit` es el tercer consumidor confirmado de `IOCryptoAcceleratorFamily` (tras `AppleMobileApNonce` y `EncryptedBlockStorage`), reforzando que ese framework es el motor criptográfico de hardware compartido por todo el dispositivo. `AppleAuthCP`, por contraste, no depende de él: habla directamente con su propio coprocesador externo vía vtable, sin pasar por el framework de aceleración genérico.
