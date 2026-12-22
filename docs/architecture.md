# Mapa de arquitectura

Vista de conjunto de cómo encajan entre sí los componentes del kernel de watchOS 6.3 (`Watch2,3`) ya documentados en la [investigación](paper/01-resumen-ejecutivo.md). Cada nodo enlaza a la página donde se decompiló/confirmó ese componente: nada de lo que aparece aquí es una relación inferida sin evidencia de código, salvo que el propio texto de la página lo marque explícitamente como inferencia.

## 1. Cadena de confianza de arranque y firma de código

La ruta que valida qué código puede ejecutarse en el kernel, desde el manifiesto IMG4 hasta el sandbox de cada proceso.

```mermaid
graph LR
    A["AppleImage4<br/>parser IMG4 + ApNonce"] -->|ancla confianza en| B["CoreTrust<br/>parser CMS/X.509"]
    B -->|usa primitivas de| C["corecrypto<br/>catálogo FIPS 140-2"]
    A -->|autoriza carga para| D["AMFI<br/>valida entitlements/firma"]
    D -->|aplica política vía| E["Sandbox<br/>motor SBPL, 69 opcodes"]
    A -.->|CA de test embebida,<br/>Prioridad #1 sin confirmar| F["¿Aceptada en producción?"]

    click A "../paper/sec3/sec3-009-3-6-ingenieria-inversa-de-codigo-real-dentro-de-appleimage4-kext-el-ha/"
    click B "../paper/sec3/sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos/"
    click C "../paper/sec3/sec3-023-3-18-com-apple-kec-corecrypto-analizado-directamente-por-primera-vez-n/"
    click D "../paper/sec3/sec3-020-3-15-primer-reversing-de-codigo-real-de-amfi-y-sandbox-hasta-ahora-sol/"
    click E "../paper/sec3/sec3-021-3-16-barrido-final-individual-sobre-amfi-sandbox-y-las-funciones-media/"
```

**Estado**: los cuatro nodos reales (A-D) están decompilados a fondo, con el hallazgo más fuerte de toda la investigación siendo la CA `"img4 test secp256r1 Root Certificate Authority"` embebida en un kext `RELEASE` (ver [§3.8](paper/sec3/sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md)). Si esa CA es aceptada en producción real (nodo punteado F) es la pregunta abierta de mayor valor de toda la investigación, sin resolver.

## 2. Cadena de cifrado de almacenamiento en reposo

Trazada de punta a punta en [§3.27](paper/sec3/sec3-031-3-27-apfs-kext-y-encryptedblockstorage-se-cierra-la-cadena-de-cifrado-.md) y [§3.24](paper/sec3/sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md).

```mermaid
graph LR
    FS["apfs.kext<br/>filesystem"] --> BLK["EncryptedBlockStorage<br/>capa de bloque"]
    BLK --> AES["IOAESAccelerator<br/>motor de cifrado HW"]
    BLK -->|envoltorio de clave de medio| AKS["AKS / SEP<br/>Apple Key Store"]
    AKS -->|wakeSEPFromNap vía| MBOX["AppleA7IOP<br/>mailbox genérico"]
    FS -->|reintentos si no listo| EFF["AppleEffaceableStorage<br/>borrado criptográfico"]

    click FS "../paper/sec3/sec3-031-3-27-apfs-kext-y-encryptedblockstorage-se-cierra-la-cadena-de-cifrado-/"
    click AKS "../paper/sec3/sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia/"
    click MBOX "../paper/sec3/sec3-054-3-49-los-ultimos-4-del-top-10-el-framework-mailbox-que-confirma-el-aop/"
```

**Estado**: arquitectura completa confirmada por código (strings `sep_wrapped`, `unwrap_media_key_from_class`). `apfs.kext` tiene un pendiente propio de atribución de tablas de dispatch, ver más abajo.

## 3. El patrón de coprocesador físico (y su única excepción confirmada)

Repetido de forma consistente en Bluetooth, NFC y háptica: el kernel del procesador de aplicaciones (AP) solo aporta un *shim* trivial de control de energía/GPIO; toda la lógica de protocolo real vive en el firmware del propio coprocesador o en userspace. La Digital Crown rompe ese patrón.

```mermaid
graph TD
    subgraph "Patrón shim trivial (3 casos confirmados)"
        BT["AppleBluetooth<br/>shim BTReset, 3 pines GPIO"]
        NFC["AppleStockholmControl<br/>shim GPIO+SPMI"]
        HAP["Taptic Engine<br/>ni siquiera un shim en el AP"]
    end
    subgraph "Excepción confirmada tras 6 intentos"
        DC["AppleLisaHIDEventDriver<br/>SÍ vive en el kernel del AP"]
    end
    BT -.->|mismo patrón que| NFC
    NFC -.->|un paso más allá| HAP
    DC -.->|rompe el patrón, confirmado también en userspace vía CSLUILisaControl| BT

    click BT "../paper/11-6-2-los-kexts-de-hardware-detras-de-esos-entitlements-por-primera-vez-con-eviden/"
    click NFC "../paper/sec3/sec3-034-3-30-nfc-apple-pay-el-chip-stockholm-y-el-mismo-patron-de-shim-ya-conf/"
    click HAP "../paper/sec3/sec3-035-3-31-taptic-engine-negativo-confirmado-y-el-patron-de-coprocesador-se-/"
    click DC "../paper/sec3/sec3-053-3-48-1-correccion-importante-la-conclusion-anterior-era-incorrecta-la-/"
```

Nota aparte, sin relación de código directa confirmada con lo anterior: [`AppleSSE`](paper/sec3/sec3-038-3-34-applesse-a-fondo-no-es-apple-pay-pero-es-autenticacion-real-de-se.md) sí vive en el kernel del AP y usa el SEP como ancla de confianza para autenticación de sesión tipo EMV, no Apple Pay como se sospechó inicialmente.

## 4. Estado de los candidatos de seguridad abiertos

Ninguno confirmado como vulnerabilidad explotable. Todos pendientes de dispositivo físico o de un símbolo de kernel-proper no disponible en este corpus.

```mermaid
graph TD
    direction LR
    classDef open stroke:#b91c1c,stroke-width:3px;
    classDef closed stroke:#15803d,stroke-width:3px;

    AUTH["AppleAuthCP<br/>bcopy sin clamp"]:::open
    MUX["usbmux<br/>asimetría handleMuxTCPInput"]:::open
    STREAM["IOStreamFamily<br/>tamaño de arg sin confirmar"]:::open
    OWL["IOBorealisOwl<br/>selector sin entitlement visible"]:::open
    ASP["ASPSupportNodes<br/>gate root NO aplicado a 2/9 selectores"]:::open
    SPU["AppleSPU ×2 UserClients<br/>haptics asimetría + ADC ambiguo"]:::open
    ACC["IOAccessoryManager::startTransmit<br/>copia sin clamp, sin gate"]:::open
    APFS["apfs.kext<br/>Tabla B sin atribuir (7 intentos)"]:::open
    SDIO["AppleSDIOA7Firmware<br/>dispatcher RTOS sin decompilar"]:::open

    click AUTH "../paper/sec3/sec3-032-3-28-appleauthcp-y-provinfoiokit-autenticacion-de-accesorios-mfi-y-un-/"
    click MUX "../paper/sec3/sec3-033-3-29-la-pila-usb-hipotesis-de-superficie-minima-refutada-no-confirmada/"
    click ASP "../paper/sec83/sec83-024-3-52-25-auditoria-de-cobertura-real-35-kexts-tenian-solo-verificacion-/"
    click APFS "../paper/sec3/sec3-031-3-27-apfs-kext-y-encryptedblockstorage-se-cierra-la-cadena-de-cifrado-/"
```

Borde rojo (`open`): candidato real sin cerrar en ninguna dirección. Ninguno con borde verde porque, por diseño, este grafo solo lista lo que sigue abierto: ver la [investigación](paper/01-resumen-ejecutivo.md) para la lista completa de hallazgos ya cerrados como confirmados seguros, incluido el único bug de memoria confirmado de todo el trabajo (`KDIURL`, cerrado sin alcanzabilidad desde userspace tras auditar los 1276 dylibs reales del runtime, ver [§3.52.14](paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md)).
