### 3.52.28 Índice de "cómo funciona" individual del resto del catálogo (consolidado desde [§3.52.18](/paper/sec83/sec83-017-3-52-18-barrido-de-profundidad-total-del-catalogo-segundo-lote-de-10-k.md)-27, sin investigación nueva)

Esta subsección no aporta reversing nuevo: reformatea en mini-párrafos individuales, uno por kext, la prosa por lotes ya escrita en [§3.52.18](/paper/sec83/sec83-017-3-52-18-barrido-de-profundidad-total-del-catalogo-segundo-lote-de-10-k.md)-25 (incluidos los dos grupos que el propio texto referencia internamente como §3.52.26 y §3.52.27), de modo que cada uno de los ~114 kexts restantes del catálogo de 162 tenga su propio rótulo "Cómo funciona internamente" trazable, igual que los ~48 componentes mayores ya cubiertos antes en el documento.

**De [§3.52.18](/paper/sec83/sec83-017-3-52-18-barrido-de-profundidad-total-del-catalogo-segundo-lote-de-10-k.md) (segundo lote de 10):**

**Cómo funciona internamente (`AppleEmbeddedUSBHost`):** 53.248 B, 9 clases reales — familia completa de hubs USB accesorio/cámara (`AppleUSB20/30AccessoryHub`, `AppleUSB20/30CameraKitHub`, `AppleEmbeddedUSBiPod`). No expone dispatch propio, solo `IOUSBUserClientInit` heredado del framework base.

**Cómo funciona internamente (`AppleSynopsysMIPIDSI`):** 49.152 B, 4 clases — `AppleSynopsysMIPIDSIController` (struct de estado de 25.792 B) más 3 funtores de callback (`ResetClockFunction`/`ProgramPartialFrameFunction`/`FrameDoneFunction`). Driver real de display MIPI-DSI, sin UserClient.

**Cómo funciona internamente (`AppleFSCompressionTypeZlib`):** 45.056 B, 1 clase. Su función de descompresión real localizada tiene el check de umbral de buffer mínimo típico de `inflate`. Es un wrapper zlib puntual con lógica propia mínima pero real, sin UserClient.

**Cómo funciona internamente (`AppleAE2Audio`):** 45.056 B, 4 clases — matriz de conmutación I2S/AOP específica del Watch (`AppleAE2I2SSwitch1/3/5`, `AppleAE2MCA`). Sin UserClient.

**Cómo funciona internamente (`AppleUSBHSIC`):** 45.056 B, 3 clases, incluido un `IOEventSource` de interrupción de puerto propio. Es un bus chip-a-chip interno, sin lógica de seguridad distintiva ni UserClient.

**Cómo funciona internamente (`Libm`, com.apple.kec.Libm):** 40.960 B, confirmado sin `__mod_init_func` — cero clases C++/IOKit. Su función real usa VFP/NEON con tablas de constantes, patrón clásico de rutina matemática por tabla+polinomio (estilo fdlibm): librería matemática pura en kernel-space, genérica por diseño.

**Cómo funciona internamente (`AppleEmbeddedUSB`):** 40.960 B, 6 clases — gestión de PHY USB más árbitro de cable (mux Lightning/USB) con su propio evento de cambio de cable (`AppleUSBCableChangeEventSource`). Real, no genérico; sin UserClient.

**Cómo funciona internamente (`pthread`, com.apple.kec.pthread):** 36.864 B, confirmado sin `__mod_init_func` — cero clases C++. Su función real usa NEON para zero-fill de buffers de pila con umbral `0x10000`, consistente con soporte de workqueue/guard de stack: pseudoextensión de soporte C puro, sin personalidad IOKit.

**Cómo funciona internamente (`AppleSDIOA7`):** 36.864 B, 8 clases, incluido un motor de colas DMA submission/completion con doorbell propio (`RIOhSubmissionRing`/`RIOhCompletionRing`/`RIOhDoorbellInterrupt`, abstracción tipo virtio/NVMe). No genérico, sin UserClient; candidato a profundizar límites de índice si se retoma.

**Cómo funciona internamente (`AppleS5L8960XDART`):** 32.768 B, IOMMU del SoC, 1 clase (`AppleS5L8960XDART.cpp`). Único de este lote con validación de rango de dirección explícita confirmada por código: accesos DVA fuera de las tablas de paginación L2/L3 generan una excepción de hardware capturada y logueada, no se permiten silenciosamente. Sin UserClient.

**De [§3.52.19](/paper/sec83/sec83-018-3-52-19-tercer-lote-de-10-kexts-genericos-decompilados-funcion-por-fun.md) (tercer lote de 10):**

**Cómo funciona internamente (`AppleSamsungSPI`):** 24.576 B, 2 clases (`AppleSamsungSPIController`, `AppleSamsungSPIControllerStats`). Driver de bus SPI, descarte de UserClient confirmado.

**Cómo funciona internamente (`AppleHIDTransportMux`):** 24.576 B, 2 clases (`AppleSPUHIDDeviceMux`, `AppleHIDTransportMux`); su función mayor valida 2 punteros de entrada no-nulos antes de operar. Sin UserClient.

**Cómo funciona internamente (`AppleARMPL080DMAC`):** 24.576 B, 1 clase; su función mayor reserva 2.176 B de pila, consistente con estado de 8 canales DMA. Controlador DMA genérico, sin UserClient.

**Cómo funciona internamente (`AppleUSBCommon`):** 20.480 B, 5 clases reales (`AppleUSBRequestPool`, `AppleUSBRequest`, `AppleUSBRequestCompleter`, `AppleUSBDescriptor`, `AppleUSBDescriptorCache`) — más estructura interna de la esperada por strings. Infraestructura común de requests USB, sin UserClient.

**Cómo funciona internamente (`AppleS5L8940XI2C`):** 20.480 B, 1 clase, con una función real `_unjamBus` (desatasco de bus I2C). Driver de bus I2C, sin UserClient.

**Cómo funciona internamente (`AppleMAX98726Audio`):** 20.480 B, 1 clase con patrón de init idempotente. Códec de audio, sin UserClient.

**Cómo funciona internamente (`AppleInterruptController`):** 20.480 B, 2 clases (no 1, incluye `AICInterruptTimestampFunction`); implementa detección de "interrupt storm". Controlador de interrupciones del SoC, sin UserClient.

**Cómo funciona internamente (`AppleS5L8960XGPIOIC`):** 20.480 B, 3 clases (no 1): `AppleS5L8960XGPIOIC`, `AppleS5L8960XGPIOFunction`, `AppleS5L8960XGPICFunction`. Controlador GPIO, sin UserClient.

**Cómo funciona internamente (`AppleT8002PMGR`):** 20.480 B, 1 clase, pero es la única de los 30 kexts de [§3.52.18](/paper/sec83/sec83-017-3-52-18-barrido-de-profundidad-total-del-catalogo-segundo-lote-de-10-k.md)-19 con una rutina aritmética propia no trivial: cálculo de razón de frecuencias de reloj vía count-leading-zeros, típico de divisor de PMGR. No boilerplate genérico, aunque sigue sin UserClient.

**Cómo funciona internamente (`AppleUSBHostCompositeDevice`):** 20.480 B, 3 clases (no 1, incluye `IOSortableConfigurationDescriptor`, `IOConfigurationDescriptorOrderedSet`); su `ConfigureDevice` real opera sobre descriptores USB compuestos vía llamada virtual a un slot de vtable grande (≈slot 230, consistente con `IOUSBHostDevice`). Sin UserClient.

**De [§3.52.20](/paper/sec83/sec83-019-3-52-20-cuarto-lote-de-11-kexts-genericos-decompilados-funcion-por-fun.md) (cuarto lote de 11):**

**Cómo funciona internamente (`dsep`):** 4.992 B, confirmado sin código ejecutable en absoluto: solo `__LINKEDIT`+`LC_SYMTAB`+`LC_UUID`, cero `__TEXT`, cero `__mod_init_func`. Es un KPI puro que re-exporta símbolos del MAC framework (`_mac_policy_register`, `_mac_vnode_label_get/set`, etc.), sin lógica propia ni UserClient.

**Cómo funciona internamente (`IOSlowAdaptiveClockingFamily`):** 16.384 B, 2 clases reales (`IOSlowAdaptiveClockingDomain`, `IOSlowAdaptiveClockingManager`). Framework vacío de gestión de reloj adaptativo, sin UserClient.

**Cómo funciona internamente (`AppleSamsungSerial`):** 16.384 B, 1 clase (`AppleSamsungSerial`), con 27 stubs de kernel helpers UART/DMA resueltos. Driver UART genérico, sin UserClient.

**Cómo funciona internamente (`AppleMAX98730Audio`):** 16.384 B, 1 clase (`AppleMAX98730Audio`); su constructor también crea un `OSSymbol` (`"actuatorChannel"`) antes del registro de clase. Códec háptico genérico, sin UserClient.

**Cómo funciona internamente (`AppleS5L8960XWatchDogTimer`):** 16.384 B, 1 clase; maneja explícitamente `PANIC_NOTIFY`/`wdog panic` confirmado por código. Watchdog de hardware, infraestructura sin superficie userland.

**Cómo funciona internamente (`AppleT8002SOCTuner`):** 16.384 B, confirma por código el patrón familia+variante-por-SoC: 2 clases reales, `AppleSOCTuner` (base/familia) y `AppleT8002SOCTuner` (subclase SoC-específica). Su `start()` lee propiedades de device-tree (`soc-tuning`, `mcc-power-gating`, `dcs-power-gating`) con checks `REQUIRE`; sin UserClient (solo canal de telemetría `IOReportLegend`).

**Cómo funciona internamente (`AppleS5L8960XNCO`):** 16.384 B; hallazgo nuevo frente al reporte de strings previo — un único `__mod_init_func` registra 2 clases reales, no 1: `AppleS5L8960XNCO` (instancia 0x70) y `AppleS5L8960XNCOFrequencyFunction` (instancia 0x1c). Sin UserClient.

**Cómo funciona internamente (`AppleUSBHostMergeProperties`):** 12.288 B, 1 clase; confirmado por código que su única función real es el merge de propiedades de device-tree (`IOProviderParentMergeProperties`/`IOProviderMergeProperties`), sin lógica de control adicional ni UserClient.

**Cómo funciona internamente (`RAMBackingStore`, parte de DiskImages):** 12.288 B, 1 clase real `KDIRAMBackingStore` — confirma por código el backend interno de disco-en-RAM ya intuido por strings. Sin UserClient propio; vive dentro del driver principal `DiskImages` ([§3.52.14](/paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md)).

**Cómo funciona internamente (`AppleS5L8920XPWM`):** 12.288 B, 1 clase (`AppleS5L8920XPWM`), driver PWM mínimo confirmado, sin UserClient.

**Cómo funciona internamente (`ReadWriteDiskImage`, parte de DiskImages):** 12.288 B, 1 clase real `KDIReadWriteDiskImage` — el stub más pequeño decompilado en toda esta fase (32 instrucciones); lógica real delegada al driver principal `DiskImages`. Sin UserClient propio.

**De [§3.52.21](/paper/sec83/sec83-020-3-52-21-quinto-lote-de-10-kexts-genericos-8-confirman-el-descarte-pero.md) (quinto lote de 10, más 2 kexts de tamaño 0):**

**Cómo funciona internamente (`AppleT8002CLPC`):** 147.456 B — NO es infraestructura genérica: 56 clases C++ reales confirmadas (`AppleCLPCAMCPerfSampler`/`Metric`, `AppleCLPCQoSSampler`/`Metric`, `AppleCLPCSchedulerSampler` —la clase más grande de todo el catálogo, 12.992 B de instancia—, `AppleCLPCFrameRateTrendController`, `AppleCLPCSchedulingLatencyController`/`Metric`, y la clase principal `AppleT8002CLPC`). Una de sus funciones de muestreo decompilada muestra el idiom clásico de popcount/bitmask para muestreo de ocupación de cores, consistente con su rol de Core/Cluster Level Performance Controller repartiendo presupuesto térmico/de rendimiento. Sin `externalMethod`/UserClient — es infraestructura interna de scheduling, no una superficie IPC, pero es el hallazgo de catalogación más grande en volumen de clases de todo el documento.

**Cómo funciona internamente (`AppleSDIOA7Firmware`):** 311.296 B; el código IOKit en sí es trivial (1 clase, `__text` de solo 832 B), pero el binario contiene un payload embebido de 298.080 B en la sección `__DATA,fwFirmwareImage`, decompilado posteriormente (ver nota de [§3.52.21](/paper/sec83/sec83-020-3-52-21-quinto-lote-de-10-kexts-genericos-8-confirman-el-descarte-pero.md) arriba): tabla de vectores de excepción ARM32 completa, bootstrap de bring-up (VBAR/VFP/MMU/caches/stack) decompilado función por función, y strings que **corrigen la hipótesis inicial** — no es el firmware del chip Broadcom, es firmware RTKit propio de Apple (`AppleSDIOA7`/`s7002sdio`) que gobierna el lado host del controlador SDIO, arquitectónicamente idéntico a `RTBuddy`. Sin strings de debug/backdoor encontradas. El dispatcher de comandos real y el punto de entrada principal del RTOS no se decompilaron, límite de alcance honesto.

**Cómo funciona internamente (`AppleUSBHub`):** 14 clases reales confirmadas, incluida `AppleUSB20InternalIntelHub`+`Client`. Hub USB interno, confirma descarte de UserClient.

**Cómo funciona internamente (`AppleUSBHostT8002`):** 17 clases reales, controlador OHCI/EHCI del SoC T8002. Confirma descarte de UserClient.

**Cómo funciona internamente (`AppleBCMWLANBusInterfaceSDIO`):** 8 clases con lógica real de selección de variante de chip WiFi (4329/4330/43430). Confirma descarte de UserClient.

**Cómo funciona internamente (`IOSDIOFamily`):** 9 clases, framework base de bus SDIO. Confirma descarte de UserClient.

**Cómo funciona internamente (`AppleARMIISAudio`):** 2 clases, driver de bus I2S de audio. Confirma descarte de UserClient.

**Cómo funciona internamente (`AppleHIDTransportFIFO`):** 5 clases, incluidas `AppleHIDTransportBootloaderRTBuddy`/`AHTRTBuddyFirmwareService` — nombres que sugieren un canal de actualización de firmware de coprocesador HID; candidato a mirar si se amplía el alcance, sin UserClient confirmado en esta pasada.

**Cómo funciona internamente (`AppleD2346PMU`):** 11 clases, acceso directo a registros de PMU vía subclases `*Function` dedicadas por tipo (ADC/Sensor/LDO/GPIO/RegisterAccess). Confirma descarte de UserClient.

**Cómo funciona internamente (`AppleT8002PDMAudio`):** 6 clases, pipeline de audio PDM/decimador. Confirma descarte de UserClient.

**Cómo funciona internamente (`IOHIDEventDriverSafeBoot`):** Tamaño 0, sin binario real — nada que decompilar, confirmado por tamaño de archivo.

**Cómo funciona internamente (`AppleUSBHostPlatformProperties`):** Tamaño 0, sin binario real — nada que decompilar, confirmado por tamaño de archivo.

**De [§3.52.22](/paper/sec83/sec83-021-3-52-22-correccion-importante-3-de-los-6-kexts-de-audio-video-display-.md) (6 kexts de audio/video/display, triage por strings corregido):**

**Cómo funciona internamente (`AppleSynopsysOTGDevice`):** 4 clases, controlador USB OTG. Confirma el descarte por código real: sin UserClient.

**Cómo funciona internamente (`AppleEmbeddedAudio`):** 5 variantes de códec I2C/actuador. Confirma el descarte por código real: sin UserClient.

**Cómo funciona internamente (`ApplePMGR`):** 3 clases, programación pura de reguladores/secuenciación de energía del SoC. Confirma el descarte por código real: sin cara de usuario.

**Cómo funciona internamente (`AppleM2ScalerCSCDriver`):** 561.152 B, ≥50 clases reales; embebe una copia completa de `IOSurfaceAcceleratorClient` (classSize 184 B, ruta fuente confirmada `IOSurfaceAccelerator-69.2.1/IOSurfaceAcceleratorClient.cpp`) con selectores reales `user_transform_surface`, `user_set_filter`/`setCustomFilter`, `user_get_iosurfaceaccelerator_id`, `copy_surface`/`blit_surface`. `setCustomFilter` decompilado sí valida ancho/alto reales antes de aceptar el filtro (si no coinciden, solo loguea, sin crash visible en ese selector). Es el lado cliente de `IOSurfaceAccelerator` para blits/transforms con contenido protegido, conectado al pipeline de display/HDCP de [§3.39](/paper/sec3/sec3-043-3-39-el-pipeline-de-display-hdcp-2-x-real-confirmado-en-un-dispositivo.md)/§3.40. Candidato real con superficie de usuario, sin vulnerabilidad confirmada ni descartada.

**Cómo funciona internamente (`AppleVXD393`):** 225.280 B; registra `AppleVXD393UserClient` real, con decenas de strings de error que nombran selectores con validación explícita de tamaño (`StartDecodeFig`, `DecodeFrameFig`, `bad decrypt input size`, `bad encryptedSliceCount`) más `SetCryptSession`/`kVASetDecryptSessionData` (sesión de descifrado DRM). Es el decodificador H.264/MPEG4 por hardware con gating de DRM; la tabla de selectores y el cuerpo de `DecodeFrameFig`/`SetCryptSession` no se decompilaron a fondo en esta pasada. Candidato real, sin vulnerabilidad confirmada ni descartada.

**Cómo funciona internamente (`AppleAVEM8`):** 704.512 B, el kext decompilado más grande de toda la sesión; registra `AppleAVEUserClient` real (472 B) junto a la clase principal `AppleAVEDriver` (11.840 B). Selectores reales nombrados por string de error: `CreateContext`, `LoadFW`, `LoadContext`, `RestoreContext`, `SaveContext`, `StopSession`, `ResetMultipass`, `CompleteFrames`, `EncodeFrame`, `EnqueueGated`. Es un encoder H.264 por hardware; `LoadFW` y `EncodeFrame` son los selectores de mayor riesgo potencial, no decompilados a fondo — su función más grande decompilada resultó ser una rutina genérica de validación de punteros/aridad, no lógica de codificación. Candidato real, sin vulnerabilidad confirmada ni descartada.

**De [§3.52.23](/paper/sec83/sec83-022-3-52-23-applesmc-tabla-de-dispatch-localizada-gating-por-entitlement-c.md):**

**Cómo funciona internamente (`AppleSMC`):** 180.224 B ([§3.20](/paper/sec3/sec3-024-3-20-busqueda-de-kexts-de-movimiento-inerciales-negativo-confirmado-y-.md)); tabla real `IOExternalMethodDispatch` localizada (stride 20, sin `allowAsync`), 4 selectores exactos. 3 de 4 selectores (structOut/structIn 60/60/88 bytes) están gateados por un chequeo de entitlement confirmado en el propio código máquina (llamada a stub que, si retorna 0, llama al logger de `"SMCSensor:UserClient is not entitled"`); el selector 0 (getter escalar simple) no pasa por ese chequeo, asimetría real pero de bajo riesgo porque no expone buffer. Sin vulnerabilidad confirmada.

**Cómo funciona internamente (`OpticalMultisensor`):** 12.288 B, sensor PPG ([§6.2](/paper/11-6-2-los-kexts-de-hardware-detras-de-esos-entitlements-por-primera-vez-con-eviden.md)); reconfirmado limpio por código independiente. 1 sola clase (classSize 0x58), sin UserClient/`externalMethod`. `start()` fija constantes de compilación (`ReportBufferEntrySize=0x400`/`MaxReportBufferCount=0x140`) sobre el HID interface del provider — puro glue HID, sin lógica propia.

**De [§3.52.24](/paper/sec83/sec83-023-3-52-24-com-apple-filesystems-hfs-kext-y-com-apple-driver-usb-networki.md) (los 2 kexts fuera del "162/162" original):**

**Cómo funciona internamente (`com.apple.filesystems.hfs.kext`):** 348.160 B; confirma `MH_MAGIC ARM V7K KEXTBUNDLE`. De sus 9 entradas `__mod_init_func`, 8 son el patrón genérico de inserción en lista enlazada sin relación con `OSMetaClass`; solo 1 es una llamada real a `OSMetaClass::OSMetaClass` que registra una única clase (`com_apple_filesystems_hfs`, classSize 0x58/88 bytes), con alta probabilidad la clase mínima de "pegamento" que XNU exige a todo kext para el mecanismo de carga `OSKext`, no un driver IOKit real. Grep sobre las 932 cstrings confirma cero menciones de `UserClient`/`externalMethod`/`IOExternalMethodDispatch`/`getTargetAndMethodForIndex`: HFS no abre superficie IOKit hacia userspace, su única interfaz es la de un filesystem BSD clásico (mount/open/read/write/ioctl/fsctl vía VFS). Un bloque candidato a función más grande (~12.368 B) es compatible con una rutina de iteración de directorio/atributos extendidos, pero no se confirmó su identidad exacta ni se decompiló a fondo (límite de herramienta documentado, no un candidato de bug).

**Cómo funciona internamente (`com.apple.driver.usb.networking`, AppleUSBNetworking):** 16.384 B; confirma `MH_MAGIC ARM V7K KEXTBUNDLE`. Su único slot `__mod_init_func` hace 3 llamadas reales a `OSMetaClass::OSMetaClass`, registrando 3 clases (más de lo que sugerían sus 3 cstrings): `AppleUSBNetworkingCommandPool` (classSize 0x30/48 B), `AppleUSBNetworkingHostCommandPool` (classSize 0x30/48 B, subclase directa de la anterior) y `AppleUSBNetworkingCommand` (classSize 0x20/32 B). Ninguna cstring menciona `UserClient`/`externalMethod`/`IOExternalMethodDispatch`: 0/3 clases exponen superficie directa a userspace. Funcionalmente es pegamento interno que coordina un pool de comandos asíncronos (patrón `IOCommandPool`/`IOCommand`) entre el driver USB host real y la capa BSD de red, exponiendo rutinas de soporte (`nameBSDInterface`/`enableBSDInterface`/`configureIPv6LLOnBSDInterface`) para que otro driver registre su interfaz de red.

**De [§3.52.25](/paper/sec83/sec83-024-3-52-25-auditoria-de-cobertura-real-35-kexts-tenian-solo-verificacion-.md) — Grupo 1 (12 kexts más pequeños, 6.600-20.480 B), más un hallazgo de tamaño 0:**

**Cómo funciona internamente (`IOHIDEventDriver`):** Tercer kext de tamaño 0 bytes detectado en la auditoría de cobertura (junto a `IOHIDEventDriverSafeBoot`/`AppleUSBHostPlatformProperties` ya documentados) — sin binario real, no aplica a decompilación.

**Cómo funciona internamente (`com.apple.kpi.mach`):** 6.600 B; confirma el patrón KPI puro (solo `__LINKEDIT`, sin `__TEXT`/`__DATA`/`__mod_init_func`, cero código propio). Reexporta 71 primitivas Mach (`_mach_absolute_time`, `_current_task`, etc.), sin UserClient.

**Cómo funciona internamente (`com.apple.kpi.unsupported`):** 12.632 B; mismo patrón KPI puro que `kpi.mach`. Reexporta 233 símbolos C++ de clases IOKit internas sin garantía de estabilidad (`IOWatchDogTimer`, `IORTC`, `IODTNVRAM`), sin UserClient.

**Cómo funciona internamente (`com.apple.kext.AppleMatch`):** 16.384 B; tiene `__text` real (0x134c B) pero cero clases `OSMetaClass` — no es un driver IOKit sino una biblioteca de funciones C plana. Su función mayor (4.596 B, ~1/3 del `__text`) es un intérprete de bytecode con dispatch por opcode compatible con un motor de expresiones regulares compiladas, coherente con su descripción de catálogo "Regular Expression Matching Engine". Sin UserClient.

**Cómo funciona internamente (`ApplePlatinumDevice`):** 12.288-16.384 B; registra 1 clase con lógica de inicialización/apertura estándar. Grep confirma ausencia de `UserClient`/`externalMethod`/`IOExternalMethodDispatch`.

**Cómo funciona internamente (`AppleDiagnosticDataAccessReadOnly`):** 12.288-16.384 B; registra 1 clase con lógica de inicialización/apertura estándar. Grep confirma ausencia de `UserClient`/`externalMethod`/`IOExternalMethodDispatch`.

**Cómo funciona internamente (`AppleEffaceableBlockDevice`):** 12.288-16.384 B; registra 1 clase con classSize 0x160/352 B, el más grande del lote, coherente con que el almacenamiento efaceable necesite más estado propio. Sus rutinas reales de lectura/escritura no se decompilaron en esta pasada (área pendiente). Grep confirma ausencia de UserClient.

**Cómo funciona internamente (`DiskImages.FileBackingStore`):** 12.288-16.384 B; registra 1 clase con lógica de inicialización/apertura estándar. Grep confirma ausencia de `UserClient`/`externalMethod`/`IOExternalMethodDispatch`.

**Cómo funciona internamente (`AppleBerylliumDisplayPMU`):** 20.480 B; registra 3 clases, no 1, en jerarquía completa (`AppleBerylliumDisplayPMU` → `AppleDisplayPMU` → `AppleDisplayPMUFunctionLDOEnable`), confirmada también por cstring de depuración completa de la operación de habilitar un LDO del PMU de pantalla sobre I2C. Sin UserClient.

**Cómo funciona internamente (`IOSlaveProcessor`):** 20.480 B; registra 4 clases en una sola función de init (`IOSlaveProcessor`/`IOSlaveEndpoint`/`IOSlaveMemory`/`IOSlaveFirmware`). Sin UserClient.

**Cómo funciona internamente (`AppleS5L8960XUSB`):** 20.480 B, 2 clases (`...USBPhy`/`...USBArbitrator`). Su `...USBPhy` es la metaclase base que extiende directamente `AppleT8002USBPhy`. Sin UserClient.

**Cómo funciona internamente (`AppleT8002USB`):** 16.384 B, 1 clase (`AppleT8002USBPhy`). Hallazgo de arquitectura sin ambigüedad: su `superMetaClassPtr` coincide byte a byte con la instancia de metaclase de `AppleS5L8960XUSBPhy` — el SoC T8002 reutiliza ese núcleo de PHY USB con una capa fina propia (sin relación con el histórico ya descartado `AppleT8002USBEHCI`). Sin UserClient.

**Cómo funciona internamente (`AppleUSBHostPacketFilter`):** 16.384 B; tiene la función más grande decompilada de todo el lote (1.772 B): un bucle completo de construcción de tabla de reglas de filtrado sobre lista enlazada, con la copia hacia hardware explícitamente acotada a 16 KiB (`cmp r8,#0x4000`) — control de límite presente, no candidato de desbordamiento. Sin UserClient.

**De §3.52.26 — Grupo 2 (11 kexts medianos, 20.480-77.824 B):**

**Cómo funciona internamente (`com.apple.kpi.bsd`):** 28.068 B; el caso trivial más extremo de la fase: `MH_MAGIC ARM V7K KEXTBUNDLE` válido pero solo con load command `__LINKEDIT`, sin `__TEXT`/`__DATA`, sin `__mod_init_func`, sin una sola clase `OSMetaClass`, sin código ejecutable. Pseudoextensión de exportación de símbolos pura — nunca puede exponer `IOUserClient` porque no es un `IOService`.

**Cómo funciona internamente (`com.apple.kpi.libkern`):** 36.892 B; mismo patrón trivial que `kpi.bsd` — solo `__LINKEDIT`, sin código ejecutable ni clases `OSMetaClass`, no puede exponer UserClient.

**Cómo funciona internamente (`com.apple.kpi.private`):** 40.588 B; mismo patrón trivial que `kpi.bsd` — solo `__LINKEDIT`, sin código ejecutable ni clases `OSMetaClass`, no puede exponer UserClient.

**Cómo funciona internamente (`com.apple.driver.watchdog`):** 20.480 B; 3 clases reales (`IOWatchdogEmbedded`/`IOWatchdogUserClient`/`IOWatchdog`) con una tabla `IOExternalMethodDispatch` real de 8 entradas (stride 20), de las cuales 6 decompiladas: getters de contador/flag, un par armar/desarmar vía `vst1.64`, y un selector con `structIn=0x400` (1024 B) de solo 9 instrucciones que devuelve un valor fijo sin leer el buffer declarado (superficie aparentemente no terminada, sin corrupción porque no toca el buffer). El acceso está gateado por chequeo de privilegio `"root"` más el entitlement `com.apple.private.iowatchdog.user-access` validado contra `true` explícito — patrón fail-closed de 2-3 gates.

**Cómo funciona internamente (`com.apple.driver.AppleDockChannel`):** 24.576 B; 3 clases con una tabla real de 3 entradas: dos selectores resuelven un `IOMemoryDescriptor` y aplican un clamp explícito de longitud contra un límite del provider antes de usarla — validación real, presente, fail-closed.

**Cómo funciona internamente (`com.apple.driver.IODARTFamily`):** 73.728 B; en vez de tabla `IOExternalMethodDispatch` clásica, tiene un `externalMethod()` old-style con switch inline perteneciente a `IODARTMapperClient` (ruta fuente embebida confirmada `IODARTFamily-185.100.1/IODARTMapperClient.cpp`). Rango de selector válido 10-16; los 7 handlers comprueban nulidad de punteros de entrada/salida antes de continuar y delegan en un helper común que divide el tamaño declarado entre un stride fijo por selector; el selector 13 añade además un límite explícito (888) antes de proceder. El helper de mapeo IOMMU en sí no se decompiló por completo (superficie localizada, no cerrada), pero todos los gates observados son fail-closed.

**Cómo funciona internamente (`IOSerialFamily`):** 5 clases, glue BSD-tty clásico. Sin UserClient.

**Cómo funciona internamente (`AppleT8002`):** 7 clases de power/performance del SoC. Sin UserClient.

**Cómo funciona internamente (`DiskImages.KernelBacked`):** 7 clases, nub delgado sin superficie propia — mismo patrón de delegación que `RAMBackingStore`. Sin UserClient.

**Cómo funciona internamente (`AppleEmbeddedAudioLibs`):** 4 clases de gestión de energía/firmware de audio. Sin UserClient.

**Cómo funciona internamente (`AppleOnboardSerial`):** Corrección de conteo más grande del grupo: de 2 strings `_HACK_*` a 14 clases reales, incluida integración con Skywalk vía `AppleOnboardSerialSkywalkPacketPool`/`...SkywalkInterface`, que sugiere un puente UART-a-red de alto rendimiento, no solo tty clásica. Sin UserClient.

**De §3.52.27 — Grupo 3 (12 kexts más grandes, 77.824-372.736 B):**

**Cómo funciona internamente (`AppleUSBOHCI`):** 86.016 B, 36 clases; confirma andamiaje IOKit base, sin UserClient propio.

**Cómo funciona internamente (`IOStorageFamily`):** 90.112 B, 30 clases; confirma andamiaje IOKit base, sin UserClient/protocolo propio.

**Cómo funciona internamente (`IONetworkingFamily`):** 114.688 B, 40 clases, incluido el protocolo KDP de depuración remota estándar de XNU; confirma andamiaje base, sin UserClient propio.

**Cómo funciona internamente (`AppleUSBEHCI`):** 200.704 B, 44 clases; confirma lo mismo con una nota positiva de hardening: existe `DARTDMACommand`, es decir, sus transferencias DMA pasan por la IOMMU (`IODARTFamily`) en vez de DMA físico directo.

**Cómo funciona internamente (`com.apple.kpi.iokit`):** 113.708 B; confirma ser una pseudoextensión `INCRLINK` sin `__mod_init_func`, pura reexportación de símbolos de `IOUserClient` para que otros kexts los resuelvan — no implementa nada propio.

**Cómo funciona internamente (`IOImageLoader`):** 77.824 B, 7 clases; expone un `IOImageLoaderUserClient` real con `IOImageLoaderHashstore` dedicado — confirma que existe una ruta de verificación de imágenes por digest, no solo un parser pasivo.

**Cómo funciona internamente (`IOBorealisOwl`):** 102.400 B, 4 clases; tiene un UserClient con métodos de despacho visibles por string, incluido `method_GetVoiceTriggerData`, auditado individualmente más arriba en esta misma sección (§3.52.27): candidato real sin explotar, sin entitlement visible en el binario pero sin poder descartar un gate declarativo externo al kext.

**Cómo funciona internamente (`corecapture`):** 126.976 B, 37 clases; backend completo de sysdiagnose/IOReporting con tres `IOUserClient` distintos (`CCPipeUserClient`/`CCDataPipeUserClient`/`CCLogPipeUserClient`), auditado individualmente más arriba (§3.52.27): confirmado seguro, los tres exigen el entitlement `com.apple.corecapture.userclient` con valor `true` explícito.

**Cómo funciona internamente (`ASPSupportNodes`):** 167.936 B, 62 clases, procesador de almacenamiento NAND; tiene un `ASPUserClient` real con 9 selectores nombrados por string (`kASPCoreDebugTunnel`, `kASPSetQosParameters`, etc.), auditado individualmente más arriba (§3.52.27): hallazgo real confirmado por código — el gate de privilegio root se calcula pero no se aplica a `kASPCoreDebugTunnel` ni a `kASPRecommendContentDeletion`, que resuelven al mismo handler con o sin privilegio.

**Cómo funciona internamente (`RTBuddy`):** 188.416 B, 115 clases resueltas; confirma por completo la hipótesis de framework genérico AP↔IOP: expone endpoints de crashlog/coredump/syslog/kdebug/management sobre un único `RTBuddyUserClient`, con una ruta de actualización de firmware real y nombrada (`_attemptFirmwareLoad`→`_loadFirmwareGated`→`_verifyBufferGated`, con `_apInitiatedUpdateGated` confirmando que el AP puede iniciar la carga) — el "verify" parece limitarse a comprobación de límites de tamaño, sin string de hash/firma/Image4 en todo el binario. Conectado con `AppleHIDTransportFIFO` ([§3.52.21](/paper/sec83/sec83-020-3-52-21-quinto-lote-de-10-kexts-genericos-8-confirman-el-descarte-pero.md)): es el canal real de actualización de firmware vía IOP. Auditado individualmente más arriba (§3.52.27): `RTBuddyVisibleMemory` vía `RTBuddyUserClient::externalMethod` CONFIRMADO SEGURO — el dispatcher solo acepta 4 selectores (0-3), el selector de índice de segmento valida explícitamente 0-7 y el "getter" solo devuelve ese índice, no una dirección de memoria.

**Cómo funciona internamente (`AppleSPU`):** 245.760 B, 84+ clases resueltas; coprocesador que agrega gestos, luz ambiental, háptica y canales de depuración ADC, expuesto vía al menos 7 `IOUserClient` distintos por subsistema (`AppleSPUAppDriverUserClient`, `AppleSPUHIDDriverUserClient`, `AppleSPUDispADCUserClient`, `AppleSPUHapticsManagerUserClient`, etc.) — la superficie IPC más amplia del catálogo tras `IOAccessoryManager`. De los 2 de 7 auditados individualmente más arriba (§3.52.27): `AppleSPUHapticsManagerUserClient` tiene asimetría de gate confirmada por código (su selector de tamaño variable exige el entitlement `com.apple.aop.haptics.set-mapping.access`, su selector de 40B fijos lo ignora por completo) — candidato real, sin explotar; `AppleSPUDispADCUserClient` tiene un selector marcado CANDIDATO REAL SIN EXPLOTAR. Quedan 5 de los 7 UserClients sin auditar.

**Cómo funciona internamente (`com.apple.iokit.IOAccessoryManager`):** 372.736 B, el kext más grande de todo el catálogo, 182 clases resueltas — el catálogo más rico de los 162. Implementa un protocolo propio "HSAID" (Host-Side Accessory ID) sobre el bus de identificación físico del conector dock, con funciones internas reales (`_startIDBusCommandInternal`, `handleIDBusCommand`/`handleIDBusResponse`/`handleIDBusState`) y variables de estado explícitas. Expone al menos 8 `IOUserClient` distintos, incluidos `HSAIDUserClientAccessory` y `HSAIDUserClientHost` — la superficie IPC más amplia confirmada del catálogo. Es la capa que detecta el accesorio en los pines del conector, negocia alimentación y arbitra el bus antes de cualquier paso criptográfico (conexión con la autenticación MFi de `AppleTriStar`/`AppleAuthCP`, sin referencia directa a esos nombres dentro del propio binario). Auditado individualmente más arriba (§3.52.27): `cancelTransmit` CONFIRMADO SEGURO; `startTransmit` CANDIDATO REAL SIN EXPLOTAR — copia bytes del llamador sin clamp de tamaño, y su `UserClient` se instancia sin ningún chequeo de entitlement/privilegio visible en el kext.
