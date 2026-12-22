## Capturas de Ghidra (grupo 1)

Las diecinueve imágenes de esta carpeta son capturas reales de pantalla, tomadas con `screencapture -l<window_id>` sobre una instancia de Ghidra corriendo en local con cada binario ya importado y analizado. No son renders ni mockups de ningún tipo, y cada una corresponde a un hallazgo concreto ya descrito en el texto de arriba.

**El núcleo central (CoreTrust/AppleImage4/AMFI/sandbox):** las cuatro piezas que validan qué código puede ejecutar el kernel, cubiertas en detalle en [§3.5](../paper/sec3/sec3-008-3-5-ingenieria-inversa-de-codigo-real-dentro-de-coretrust-kext-watchos.md)-[§3.9](../paper/sec3/sec3-014-3-9-amfi-y-sandbox-watchos-6-3-versiones-exactas-de-codigo-fuente-conf.md) del whitepaper.

La función de entrada de `AppleImage4` es el primer punto donde el kext recibe un manifiesto IMG4 y decide qué hacer con él; tiene catorce referencias cruzadas desde otras funciones del binario, lo que confirma que es un punto de paso real, no una ruta muerta. La captura muestra el listado Thumb-2 junto al pseudo-C que decompila Ghidra, con esas catorce referencias visibles en el panel lateral.

![función de entrada de AppleImage4, listado Thumb-2 y pseudo-C decompilado, catorce referencias cruzadas visibles](../assets/img/ghidra_real_image4_entry.png)

Una vez dentro, el manifiesto se valida propiedad por propiedad: esta función de 966 bytes recorre las diecinueve propiedades del manifiesto IMG4 una a una, comprobando cada una contra lo que el firmware espera. Es la función que de verdad decide si el manifiesto es aceptable, no solo si tiene el formato correcto.

![la función de 966 bytes que recorre las diecinueve propiedades del manifiesto IMG4](../assets/img/ghidra_real_validador_tabla_propiedades.png)

El propio certificado embebido en el kext (el que se documenta en [§3.8](../paper/sec3/sec3-011-3-8-los-certificados-raiz-reales-embebidos-en-appleimage4-incluida-una.md)) se consume en una función que lee directamente el par de punteros al certificado, sin pasar por ninguna capa intermedia de abstracción.

![la función que lee directamente el par de punteros del certificado embebido](../assets/img/ghidra_real_cert_consumer.png)

Todas las clases C++ de IOKit se registran en el sistema a través de un constructor `OSMetaClass`, que es el mecanismo que después permite usar `alloc()` para fijar con certeza el tamaño exacto de una instancia (la técnica usada en varias secciones de este trabajo para identificar vtables). Esta captura muestra uno real, con el nombre de la clase y el tamaño de instancia visibles directamente en el código, no inferidos.

![un constructor OSMetaClass real, con el nombre de clase y el tamaño de instancia visibles](../assets/img/ghidra_real_osmetaclass_ctor.png)

El sandbox de watchOS no interpreta las reglas de un perfil directamente: las compila a bytecode SBPL y las ejecuta con un intérprete propio dentro del kernel. Esta captura es ese motor del intérprete, la pieza que de verdad decide si una operación concreta está permitida o no para un proceso sandboxed.

![el motor del intérprete de bytecode SBPL de sandbox](../assets/img/ghidra_real_sbpl_engine.png)

**Los coprocesadores y el patrón físico/continuo:** el patrón de shim trivial descrito en el [mapa de arquitectura](../architecture.md), confirmado aquí en código real para Bluetooth. `BTReset` es la única clase real de todo `AppleBluetooth`: el resto del kext es, literalmente, un shim que reenvía al coprocesador físico sin lógica propia. Esta captura es su constructor, la prueba de que no hay más clases escondidas detrás.

![el constructor de BTReset, la única clase de AppleBluetooth](../assets/img/ghidra_real_btreset.png)

**corecrypto, la implementación de Shamir no buscada:** hallazgo de [§3.18](../paper/sec3/sec3-023-3-18-com-apple-kec-corecrypto-analizado-directamente-por-primera-vez-n.md), encontrado al analizar `com.apple.kec.corecrypto` directamente en vez de solo como destino de llamadas externas. El string `ccss_shamir_poly_coefficient`, junto a strings de RSA y de la primalidad de Miller-Rabin, fue lo que reveló que este kext implementa compartición de secretos de Shamir, algo que no se estaba buscando y que no aparece documentado en ningún sitio público sobre `corecrypto`.

![el string ccss_shamir_poly_coefficient junto a strings de RSA y Miller-Rabin](../assets/img/ghidra_real_corecrypto_shamir.png)

A partir de ese string se localizó la función real que indexa el polinomio de Shamir, con su propio chequeo de límites antes de acceder al coeficiente correspondiente: confirma que la implementación no es un resto de código muerto, sino una función completa y usada.

![la función real que indexa el polinomio de Shamir, con su chequeo de límites](../assets/img/ghidra_real_corecrypto_shamir_func.png)

**El driver WiFi, el kext más grande del catálogo:** `AppleBCMWLANCore`, auditado por muestra en [§3.22](../paper/sec3/sec3-026-3-22-applebcmwlancore-el-kext-mas-grande-del-catalogo-auditado-por-mue.md). Dentro del código que gestiona la lista de beacons recibidos hay una función que emite el string de depuración `"WTF? The beacon list is NULL"`: el canario de pila visible junto a ella confirma que es código real compilado con las protecciones habituales, no un resto de debug sin compilar.

![la función que emite el string "WTF? The beacon list is NULL", con el canario de pila visible](../assets/img/ghidra_real_wifi_wtf_function.png)

**FairPlay y el patrón de delegación:** la tabla de dispatch de `FairPlayIOKit`/LSKD de [§3.23](../paper/sec3/sec3-027-3-23-fairplay-lskd-tabla-de-dispatch-real-que-resulta-ser-pura-delegac.md) resulta ser pura delegación, no lógica propia: cada selector reenvía la llamada a otra parte del sistema en vez de implementar algo él mismo. El constructor de `FairPlayIOKit`, con el string del nombre de clase visible, confirma que la clase existe tal cual se documenta, no es una suposición sobre un símbolo sin nombre.

![el constructor de FairPlayIOKit, con el string del nombre de clase visible](../assets/img/ghidra_real_fairplay_ctor.png)

**AppleSSE, identificado por primera vez:** confirmado en [§3.34](../paper/sec3/sec3-038-3-34-applesse-a-fondo-no-es-apple-pay-pero-es-autenticacion-real-de-se.md) como autenticación de sesión real con el SEP como ancla de confianza, no Apple Pay como se sospechaba al principio. Esta es su función de dispatch real: los `AssertMacros` visibles justo antes del salto por selector son los que validan la entrada antes de ceder el control a la rama correspondiente.

![la función de dispatch real de AppleSSE, con los AssertMacros visibles antes del salto por selector](../assets/img/ghidra_real_applesse_dispatch.png)

**La anomalía JTAG de AppleAstrisGpioProbe:** la anomalía estructural de [§3.37](../paper/sec3/sec3-041-3-37-appleastrisgpioprobe-una-anomalia-estructural-real-en-la-logica-d.md), sin validar del todo a fecha de este documento. La captura muestra la lógica real de `start()`, con las dos condiciones (`sl` y `SecureRoot`) que deciden si hace falta pasar el boot-arg correspondiente para que el acceso JTAG quede habilitado.

![la lógica real de start(), con las dos condiciones sl/SecureRoot que deciden si se exige el boot-arg](../assets/img/ghidra_real_astris_jtag_logic.png)

**El "campo de stubs" que oculta el dispatcher de AppleSEPUserClient:** parte de la interfaz AP↔SEP cubierta en [§3.24](../paper/sec3/sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md). La captura muestra varios strings `"static IOReturn AppleSEPUserClient::DispatchU..."` consecutivos; los `REQUIRE_fail` adyacentes a cada uno confirman que hay un chequeo real antes de cada rama del dispatch, no solo un mensaje de log sin consecuencia.

![varios strings "static IOReturn AppleSEPUserClient::DispatchU..." consecutivos, con sus REQUIRE_fail adyacentes](../assets/img/ghidra_real_sepuserclient_selectors.png)

**La GPU, con validación real y un dispatch indirecto sin resolver:** `AGXGX2` de [§3.44](../paper/sec3/sec3-048-3-44-agxgx2-gpu-validacion-real-confirmada-en-la-ruta-de-comandos-con-.md). Esta es la función de ingesta de comandos: el `cmp.w` visible contra los dos selectores especiales es el punto exacto donde la validación real ocurre antes de ceder el control a la ruta de ejecución de la GPU.

![la función de ingesta de comandos de AGXGX2, con el cmp.w contra los dos selectores especiales visible](../assets/img/ghidra_real_agx_gpu_command.png)

**El driver táctil, con su tabla de dispatch real:** el selector 1 de `AppleMultitouchDriver` valida los punteros de entrada antes de copiar 520 bytes, el mismo patrón defensivo repetido en todo este catálogo. La captura muestra ese selector con el string del nombre de la clase y la validación de punteros justo antes de la copia.

![el selector 1 de AppleMultitouchDriver, con el string de la clase y la validación de punteros antes de la copia de 520 bytes](../assets/img/ghidra_real_multitouch_selector1.png)

**LSKDIOKit, el único binario con ofuscación deliberada:** cubierto en [§3.51](../paper/sec3/sec3-056-3-51-lskdiokit-el-unico-binario-del-catalogo-analizado-con-ofuscacion.md). Las multiplicaciones por constantes mágicas y el XOR antes de la llamada indirecta que se ven en esta captura son el propio mecanismo de ofuscación, no ruido del decompilador: el binario está deliberadamente escrito para dificultar el análisis estático.

![la aritmética ofuscada real del dispatcher, multiplicaciones por constantes mágicas y XOR antes de la llamada indirecta](../assets/img/ghidra_real_lskdiokit_obfuscated_dispatch.png)

**El parser del formato de imagen de disco, validado de verdad:** `DiskImages.UDIFDiskImage`, el kext hermano del over-read de 1 byte de [§3.52.14](../paper/sec83/sec83-013-3-52-14-diskimages-kdiurl-confirmado-un-over-read-de-heap-de-1-byte-en.md), aunque su clase no tiene relación directa con el bug de `KDIURL`: su `probe()` sí valida el tamaño del dispositivo antes de calcular dónde cae el trailer `koly` que marca el final de la imagen.

![la función probe() real que detecta el trailer koly, con el chequeo de tamaño del dispositivo antes de calcular el offset](../assets/img/ghidra_real_udif_probe_koly.png)

**El controlador físico del conector:** `AppleTriStar` de [§3.47](../paper/sec3/sec3-051-3-47-appletristar-el-controlador-fisico-del-conector-activo-y-no-vesti.md), activo y no vestigial, aunque sin conexión directa confirmada con la autenticación MFi. La captura muestra la función del handshake de identificación, con el buffer fijo de 6 bytes y el cálculo del CRC que valida la respuesta del conector físico.

![la función del handshake de identificación de AppleTriStar, con el buffer fijo de 6 bytes y el cálculo del CRC](../assets/img/ghidra_real_tristar_id_handshake.png)

**El canal mailbox que confirma el patrón del coprocesador hasta el SEP:** `AppleA7IOP`, cubierto en [§3.49](../paper/sec3/sec3-054-3-49-los-ultimos-4-del-top-10-el-framework-mailbox-que-confirma-el-aop.md). El string literal `"virtual IOReturn AppleA7IOP::wakeSEPFromNap()"` confirma, con su propio nombre, que es el kernel el que despierta al SEP a través de este canal, no al revés.

![el string literal "virtual IOReturn AppleA7IOP::wakeSEPFromNap()"](../assets/img/ghidra_real_a7iop_wakesep.png)
