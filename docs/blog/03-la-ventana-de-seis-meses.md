## Cronología: introducción de CoreTrust/AppleImage4 (2017-2018)

Diffeando el catálogo de kexts prelinked entre builds consecutivos con un parser propio en Python, porque el XML del `__PRELINK_INFO` usa atributos `ID`/`IDREF` para deduplicar enteros repetidos, y una regex de ventana ingenua da resultados que cambian entre ejecuciones del mismo script sobre el mismo fichero. Lo descubrí porque el mismo script me dio dos versiones distintas de AMFI (`2.0.0` y `1.0.5`) en dos corridas separadas. Reescribí el parser para trackear profundidad de `<dict>`/`</dict>` y verificarlo contra grep manual byte a byte antes de confiar en el resultado.

Con el parser correcto, el diff entre 4.3 (marzo 2018, [último build confirmado sin CoreTrust/AppleImage4](../paper/sec3/sec3-003-3-0-2-quinto-punto-temporal-watchos-4-3-marzo-2018-build-15t212-sha-25.md)) y 5.0 (septiembre 2018) da esto:

```
4.3 -> 5.0
+ com.apple.kext.CoreTrust
+ com.apple.security.AppleImage4
```

Nada antes. Presente después. Confirmado en los cinco puntos temporales analizados (3.2.3, 4.0, 4.3, 5.0, 6.3), con los dos builds intermedios adicionales (5.3.9 descartado, 6.2.9 usado después para otra cosa) sin alterar la conclusión.

`AppleImage4` lleva su fecha de compilación real embebida en una cadena de versión:

```
Darwin Image4 Validation Extension Version 1.0.0: Tue Aug 14 22:19:21 PDT 2018;
root:AppleImage4-1.200.18~664/AppleImage4/RELEASE_ARMV7K
```

14 de agosto de 2018, 22:19 hora del Pacífico. No es "en algún punto de esa ventana de seis meses", sino un día y una hora concretos, extraídos directamente del binario que corrió en el dispositivo.

El mismo diff de kexts tira otra cosa, menos dramática pero igual de concreta: [quince drivers](../paper/sec3/sec3-005-3-2-poda-de-superficie-de-ataque-drivers-eliminados.md) de banda base celular y controladores USB de chip antiguo desaparecen en la misma ventana: `AppleBasebandN61`, `usb.hsic.cellular`, la familia `AppleS5L8960XUSB*`, `AppleUSBEHCIARM`, `AppleUSBOHCIARM`, entre otros. Ninguno tiene sentido en un `Watch2,3` de 38mm sin celular. Es poda real de superficie de ataque, no una suposición: el código simplemente dejó de estar en el firmware.

También cambió el número de versión declarado de los kexts sin que el tamaño del binario lo acompañe, [una trampa metodológica que vale la pena documentar aparte](../paper/sec3/sec3-006-3-3-nota-metodologica-el-numero-de-version-de-un-kext-no-es-fiable.md). Vale la pena tenerlo en cuenta si alguien intenta usar el string de versión de un kext como fingerprint de parche: AMFI mantiene el string `1.0.5` entre 2017 y 2020, pero su tamaño compilado cae de 122.880 a 69.632 bytes, un 43% menos. `security.sandbox` mantiene `300.0` en ambos extremos, pero su tamaño sube un 54%. El número de versión declarado no refleja cambios de código reales.
