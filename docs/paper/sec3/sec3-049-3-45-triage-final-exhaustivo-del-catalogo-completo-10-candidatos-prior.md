### 3.45 Triage final exhaustivo del catálogo completo: 10 candidatos priorizados sobre los ~100 kexts restantes

Con ~55 kexts ya tocados con algún nivel de análisis, se comparó la lista completa contra los 162 del catálogo. **~45 kexts descartados explícitamente como framework base genérico** por nombre bien conocido (IOHIDFamily, IOUSBDeviceFamily, IOStorageFamily, IOSurface, los `com.apple.kpi.*`, buses DMA/PWM/I2C genéricos per-SoC, codecs de audio genéricos, DiskImages, 3 kexts de 0 bytes, etc.): no se decompilan por ser infraestructura base sin lógica propia, no por omisión. Quedan **~55 "drivers concretos" sin tocar**.

**10 candidatos priorizados:**

- `AppleTriStar` (90.112 B): en iPhone es el chip controlador/autenticador del conector Lightning, máxima relevancia por historial del nombre.
- `AppleFirmwareUpdateKext` (49.152 B): gestión de actualización de firmware, potencialmente crítico.
- `AppleM68Buttons` (77.824 B): botones físicos, candidato directo para cerrar la pregunta de entrada física que lleva 4 negativos consecutivos.
- `AppleMultitouchDriver` (106.496 B).
- `AppleA7IOP` (98.304 B): protocolo de comunicación con el AOP, conecta con el patrón de coprocesador confirmado 4 veces.
- `AGXFirmwareKextGX2` (233.472 B): firmware companion de la GPU ya parcialmente reversada en [§3.44](sec3-048-3-44-agxgx2-gpu-validacion-real-confirmada-en-la-ruta-de-comandos-con-.md).
- `AppleLisaHIDEventDriver` (24.576 B).
- `AppleS8000AES` (24.576 B): AES por hardware específico de SoC, complementa [§3.21](sec3-025-3-21-iocryptoacceleratorfamily-aceleracion-criptografica-por-hardware-.md).
- `IOTextEncryptionFamily` (20.480 B): cifrado directo por nombre, nunca mirado.
- `AppleNANDConfigAccess` (12.288 B): acceso a configuración NAND, relevante para la cadena APFS→AKS→SEP ya trazada.
