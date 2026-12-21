## 1. Metodología

| Firmware | Build | Fecha | Fuente | SHA-256 |
|---|---|---|---|---|
| watchOS 3.2.3 | 14V753 | 2017-07-19 | CDN Apple (secure-appldnld.apple.com) | No publicado en appledb.dev; descarga HTTPS directa confirmada |
| watchOS 4.0 | 15R372 | 2017-09-19 | CDN Apple (secure-appldnld.apple.com) | `32da4813838d178bbdbfd214f75050ba3f60b274612d19ca9cbd7c83f6a04589` |
| watchOS 4.3 | 15T212 | 2018-03-29 | CDN Apple (secure-appldnld.apple.com) | `6ba82616f90bb3a972c2d249e32a0312ed0ffb485d3333a4a46e983ae1dab627` |
| watchOS 5.0 | 16R364 | 2018-09-17 | CDN Apple (updates.cdn-apple.com) | `7e8fa49a843dd78b7fb9af8adecf58358a7fe64b3a2d97e01c3888a583afbc0d` |
| watchOS 5.3.9 *(descartado, ver [§8.1](14-8-1-pista-de-investigacion-novedosa-cve-2020-27951-sin-writeup-publico.md))* | 16U693 | 2020-11-05 | CDN Apple (updates.cdn-apple.com) | `e73761ef9051cb9d341a6b6af2ccf2161f11c2a418b666f814f760414c6e296d` |
| watchOS 6.2.9 | 17U203 | 2020-11-05 | CDN Apple (updates.cdn-apple.com) | `efecad6e0f878aa266a6b2281bd6d0ce34220e085adce40a761d45fd80d44843` |
| watchOS 6.3 | 17U208 | 2020-12-14 | archive.org (mirror, Apple ya no lo aloja) | `550fc9e9e9105c23f76d3b35b17b509679a12ae766794b8effcc99f11786b9a0`, coincide exacto con appledb.dev |

Dispositivo: `Watch2,3` (Apple Watch Series 2, 38mm, sin celular), chip aplicación `T8002/S1P` (ARMv7k), `ApBoardID=0x0C`, `ApChipID=0x8002`, SEP `ChipID=0x20211`.

Herramienta principal: `blacktop/ipsw` v3.1.763 (extracción IPSW/OTA, parsing Mach-O, DeviceTree, IMG4).

**Limitación inicial, resuelta más adelante:** la herramienta `ipsw` no soporta el parsing del `dyld_shared_cache` formato `v1` (ARMv7k) ni la extracción de dylibs individuales de él sin `dsc_extractor.bundle`, que requiere Xcode completo (no instalado al principio de este trabajo, solo las Command Line Tools). El análisis de espacio de usuario se limitó durante esa fase a `strings` sobre el blob completo, documentado explícitamente en cada hallazgo correspondiente. Esta limitación se superó más adelante al instalar Xcode completo: ver [§3.48.1](sec3/sec3-053-3-48-1-correccion-importante-la-conclusion-anterior-era-incorrecta-la-.md), donde `ipsw dyld split -x /Applications/Xcode.app` delega en el `dsc_extractor.bundle` nativo y parte el cache completo en 1276 dylibs reales de userspace.
