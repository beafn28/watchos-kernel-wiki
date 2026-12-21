## Capturas de Ghidra (grupo 1)

Las diecinueve imágenes de esta carpeta son capturas reales de pantalla, tomadas con `screencapture -l<window_id>` sobre una instancia de Ghidra corriendo en local con cada binario ya importado y analizado. No son renders ni mockups de ningún tipo, y cada una corresponde a un hallazgo concreto ya descrito en el texto de arriba.

**El núcleo central (CoreTrust/AppleImage4/AMFI/sandbox):** las cuatro piezas que validan qué código puede ejecutar el kernel, cubiertas en detalle en [§3.5](../paper/sec3/sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md)-[§3.9](../paper/sec3/sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md) del whitepaper.

![función de entrada de AppleImage4, listado Thumb-2 y pseudo-C decompilado, catorce referencias cruzadas visibles](../assets/img/ghidra_real_image4_entry.png)

![la función de 966 bytes que recorre las diecinueve propiedades del manifiesto IMG4](../assets/img/ghidra_real_validador_tabla_propiedades.png)

![la función que lee directamente el par de punteros del certificado embebido](../assets/img/ghidra_real_cert_consumer.png)

![un constructor OSMetaClass real, con el nombre de clase y el tamaño de instancia visibles](../assets/img/ghidra_real_osmetaclass_ctor.png)

![el motor del intérprete de bytecode SBPL de sandbox](../assets/img/ghidra_real_sbpl_engine.png)

**Los coprocesadores y el patrón físico/continuo:** el patrón de shim trivial descrito en el [mapa de arquitectura](../architecture.md), confirmado aquí en código real para Bluetooth.

![el constructor de BTReset, la única clase de AppleBluetooth](../assets/img/ghidra_real_btreset.png)

**corecrypto, la implementación de Shamir no buscada:** hallazgo de [§3.18](../paper/sec3/sec3-023-3-18-com-apple-kec-corecrypto-analizado-directamente-por-primera-vez-n.md), encontrado al analizar `com.apple.kec.corecrypto` directamente en vez de solo como destino de llamadas externas.

![el string ccss_shamir_poly_coefficient junto a strings de RSA y Miller-Rabin](../assets/img/ghidra_real_corecrypto_shamir.png)

![la función real que indexa el polinomio de Shamir, con su chequeo de límites](../assets/img/ghidra_real_corecrypto_shamir_func.png)

**El driver WiFi, el kext más grande del catálogo:** `AppleBCMWLANCore`, auditado por muestra en [§3.22](../paper/sec3/sec3-026-3-22-applebcmwlancore-el-kext-mas-grande-del-catalogo-auditado-por-mue.md); el string confirma de quién es realmente el mensaje de depuración.

![la función que emite el string "WTF? The beacon list is NULL", con el canario de pila visible](../assets/img/ghidra_real_wifi_wtf_function.png)

**FairPlay y el patrón de delegación:** la tabla de dispatch de `FairPlayIOKit`/LSKD de [§3.23](../paper/sec3/sec3-027-3-23-fairplay-lskd-tabla-de-dispatch-real-que-resulta-ser-pura-delegac.md) resulta ser pura delegación, no lógica propia.

![el constructor de FairPlayIOKit, con el string del nombre de clase visible](../assets/img/ghidra_real_fairplay_ctor.png)

**AppleSSE, identificado por primera vez:** confirmado en [§3.34](../paper/sec3/sec3-038-3-34-applesse-a-fondo-no-es-apple-pay-pero-es-autenticacion-real-de-se.md) como autenticación de sesión real con el SEP como ancla de confianza, no Apple Pay como se sospechaba al principio.

![la función de dispatch real de AppleSSE, con los AssertMacros visibles antes del salto por selector](../assets/img/ghidra_real_applesse_dispatch.png)

**La anomalía JTAG de AppleAstrisGpioProbe:** la anomalía estructural de [§3.37](../paper/sec3/sec3-041-3-37-appleastrisgpioprobe-una-anomalia-estructural-real-en-la-logica-d.md), sin validar del todo a fecha de este documento.

![la lógica real de start(), con las dos condiciones sl/SecureRoot que deciden si se exige el boot-arg](../assets/img/ghidra_real_astris_jtag_logic.png)

**El "campo de stubs" que oculta el dispatcher de AppleSEPUserClient:** parte de la interfaz AP↔SEP cubierta en [§3.24](../paper/sec3/sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md); los `REQUIRE_fail` adyacentes a cada string confirman gating real, no solo logging.

![varios strings "static IOReturn AppleSEPUserClient::DispatchU..." consecutivos, con sus REQUIRE_fail adyacentes](../assets/img/ghidra_real_sepuserclient_selectors.png)

**La GPU, con validación real y un dispatch indirecto sin resolver:** `AGXGX2` de [§3.44](../paper/sec3/sec3-048-3-44-agxgx2-gpu-validacion-real-confirmada-en-la-ruta-de-comandos-con-.md); la comparación contra los dos selectores especiales es el punto exacto donde la validación real ocurre antes de ceder el control.

![la función de ingesta de comandos de AGXGX2, con el cmp.w contra los dos selectores especiales visible](../assets/img/ghidra_real_agx_gpu_command.png)

**El driver táctil, con su tabla de dispatch real:** el selector 1 de `AppleMultitouchDriver` valida los punteros de entrada antes de copiar 520 bytes, el mismo patrón defensivo repetido en todo este catálogo.

![el selector 1 de AppleMultitouchDriver, con el string de la clase y la validación de punteros antes de la copia de 520 bytes](../assets/img/ghidra_real_multitouch_selector1.png)

**LSKDIOKit, el único binario con ofuscación deliberada:** cubierto en [§3.51](../paper/sec3/sec3-056-3-51-lskdiokit-el-unico-binario-del-catalogo-analizado-con-ofuscacion.md); las multiplicaciones por constantes mágicas y el XOR antes de la llamada indirecta son el propio mecanismo de ofuscación, no ruido del decompilador.

![la aritmética ofuscada real del dispatcher, multiplicaciones por constantes mágicas y XOR antes de la llamada indirecta](../assets/img/ghidra_real_lskdiokit_obfuscated_dispatch.png)

**El parser del formato de imagen de disco, validado de verdad:** `DiskImages.UDIFDiskImage`, el kext hermano del over-read de 1 byte de [§3.52.14](../paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md); su `probe()` sí valida el tamaño del dispositivo antes de calcular dónde cae el trailer.

![la función probe() real que detecta el trailer koly, con el chequeo de tamaño del dispositivo antes de calcular el offset](../assets/img/ghidra_real_udif_probe_koly.png)

**El controlador físico del conector:** `AppleTriStar` de [§3.47](../paper/sec3/sec3-051-3-47-appletristar-el-controlador-fisico-del-conector-activo-y-no-vesti.md), activo y no vestigial, aunque sin conexión directa confirmada con la autenticación MFi.

![la función del handshake de identificación de AppleTriStar, con el buffer fijo de 6 bytes y el cálculo del CRC](../assets/img/ghidra_real_tristar_id_handshake.png)

**El canal mailbox que confirma el patrón del coprocesador hasta el SEP:** `AppleA7IOP`, cubierto en [§3.49](../paper/sec3/sec3-054-3-49-los-ultimos-4-del-top-10-el-framework-mailbox-que-confirma-el-aop.md); el string literal confirma que es el propio kernel el que despierta al SEP, no al revés.

![el string literal "virtual IOReturn AppleA7IOP::wakeSEPFromNap()"](../assets/img/ghidra_real_a7iop_wakesep.png)
