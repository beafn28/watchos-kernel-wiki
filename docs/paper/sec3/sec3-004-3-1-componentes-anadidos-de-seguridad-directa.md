### 3.1 Componentes añadidos de seguridad directa

| Kext | Rol | Nota |
|---|---|---|
| `com.apple.kext.CoreTrust` | Validación independiente de certificados de firma de código | **Corrección tras verificación (ver §8): la cita original "CVE-2021-30983, Siguza" no se pudo confirmar por búsqueda y se retira.** La CVE de CoreTrust verificada públicamente es **CVE-2023-41991** (bypass de validación multi-firmante, créditos a Citizen Lab y Google TAG, afecta iOS 14.0–16.6.1, corregida en 16.7/17.0.1) — varios años posterior a la introducción del kext que documentamos aquí (2018) |
| `com.apple.security.AppleImage4` | Verificación IMG4 a nivel de kernel | El soporte IMG4 ya existía a nivel de bootloader en 2017 (`image4-supported` en DeviceTree); lo nuevo es su enforcement en el propio kernel |
| `com.apple.driver.AppleEffaceableStorage` + `AppleEffaceableBlockDevice` | Borrado seguro de claves | — |
| `com.apple.driver.AppleMobileApNonce` | Anti-replay de nonce de arranque | — |
