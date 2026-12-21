## Capturas de Ghidra (grupo 1)

Las diecinueve imágenes de esta carpeta son capturas reales de pantalla, tomadas con `screencapture -l<window_id>` sobre una instancia de Ghidra corriendo en local con cada binario ya importado y analizado — no son renders ni mockups de ningún tipo, y cada una corresponde a un hallazgo concreto ya descrito en el texto de arriba.

**El núcleo central (CoreTrust/AppleImage4/AMFI/sandbox):**

![función de entrada de AppleImage4, listado Thumb-2 y pseudo-C decompilado, catorce referencias cruzadas visibles](../assets/img/ghidra_real_image4_entry.png)

![la función de 966 bytes que recorre las diecinueve propiedades del manifiesto IMG4](../assets/img/ghidra_real_validador_tabla_propiedades.png)

![la función que lee directamente el par de punteros del certificado embebido](../assets/img/ghidra_real_cert_consumer.png)

![un constructor OSMetaClass real, con el nombre de clase y el tamaño de instancia visibles](../assets/img/ghidra_real_osmetaclass_ctor.png)

![el motor del intérprete de bytecode SBPL de sandbox](../assets/img/ghidra_real_sbpl_engine.png)

**Los coprocesadores y el patrón físico/continuo:**

![el constructor de BTReset, la única clase de AppleBluetooth](../assets/img/ghidra_real_btreset.png)

**corecrypto, la implementación de Shamir no buscada:**

![el string ccss_shamir_poly_coefficient junto a strings de RSA y Miller-Rabin](../assets/img/ghidra_real_corecrypto_shamir.png)

![la función real que indexa el polinomio de Shamir, con su chequeo de límites](../assets/img/ghidra_real_corecrypto_shamir_func.png)

**El driver WiFi, el kext más grande del catálogo:**

![la función que emite el string "WTF? The beacon list is NULL", con el canario de pila visible](../assets/img/ghidra_real_wifi_wtf_function.png)

**FairPlay y el patrón de delegación:**

![el constructor de FairPlayIOKit, con el string del nombre de clase visible](../assets/img/ghidra_real_fairplay_ctor.png)

**AppleSSE, identificado por primera vez:**

![la función de dispatch real de AppleSSE, con los AssertMacros visibles antes del salto por selector](../assets/img/ghidra_real_applesse_dispatch.png)

**La anomalía JTAG de AppleAstrisGpioProbe:**

![la lógica real de start(), con las dos condiciones sl/SecureRoot que deciden si se exige el boot-arg](../assets/img/ghidra_real_astris_jtag_logic.png)

**El "campo de stubs" que oculta el dispatcher de AppleSEPUserClient:**

![varios strings "static IOReturn AppleSEPUserClient::DispatchU..." consecutivos, con sus REQUIRE_fail adyacentes](../assets/img/ghidra_real_sepuserclient_selectors.png)

**La GPU, con validación real y un dispatch indirecto sin resolver:**

![la función de ingesta de comandos de AGXGX2, con el cmp.w contra los dos selectores especiales visible](../assets/img/ghidra_real_agx_gpu_command.png)

**El driver táctil, con su tabla de dispatch real:**

![el selector 1 de AppleMultitouchDriver, con el string de la clase y la validación de punteros antes de la copia de 520 bytes](../assets/img/ghidra_real_multitouch_selector1.png)

**LSKDIOKit, el único binario con ofuscación deliberada:**

![la aritmética ofuscada real del dispatcher — multiplicaciones por constantes mágicas y XOR antes de la llamada indirecta](../assets/img/ghidra_real_lskdiokit_obfuscated_dispatch.png)

**El parser del formato de imagen de disco, validado de verdad:**

![la función probe() real que detecta el trailer koly, con el chequeo de tamaño del dispositivo antes de calcular el offset](../assets/img/ghidra_real_udif_probe_koly.png)

**El controlador físico del conector:**

![la función del handshake de identificación de AppleTriStar, con el buffer fijo de 6 bytes y el cálculo del CRC](../assets/img/ghidra_real_tristar_id_handshake.png)

**El canal mailbox que confirma el patrón del coprocesador hasta el SEP:**

![el string literal "virtual IOReturn AppleA7IOP::wakeSEPFromNap()"](../assets/img/ghidra_real_a7iop_wakesep.png)
