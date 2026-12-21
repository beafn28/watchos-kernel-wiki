## Notas adicionales sin impacto de seguridad

Esto no tiene impacto de seguridad. Es lo que se encuentra al leer strings durante horas y que vale la pena anotar aunque no vaya a ningún sitio.

**Un mensaje de desarrollador, sin cifrar, en el kernelcache que corre en dispositivos reales:**
```
%s@%d: WTF?  The beacon list is NULL
```
En `all_strings_323.txt`, watchOS 3.2.3. Nadie lo limpió antes de compilar la build de release.

Ese mismo "WTF" tiene dueño confirmado, de paso: vive en [`AppleBCMWLANCore`](../paper/sec3/sec3-026-3-22-applebcmwlancore-el-kext-mas-grande-del-catalogo-auditado-por-mue.md), el driver del chip WiFi Broadcom, el binario más grande de todo el catálogo. Y en ese mismo terreno de networking apareció otra curiosidad menor, esta sin ningún misterio de nombre: [el "doorbell overflow" de `IOSkywalkFamily`](../paper/sec3/sec3-040-3-36-ioskywalkfamily-el-doorbell-overflow-es-diagnostico-no-una-defens.md), el framework de red moderno del sistema. Suena a bug de memoria por el nombre, pero decompilado resultó ser justo lo contrario: un contador de notificaciones de transmisión que se compara contra un límite leído como boot-arg, y que está desactivado por defecto (límite en cero, check nunca se dispara). No protege contra un valor que un atacante externo controle; protege contra un driver interno mal comportado inundando la cola, y solo si alguien activó el límite a mano. El nombre asustaba más que el código.

**Dos símbolos con el prefijo `_HACK_` literal, también sin ofuscar:**
```
_HACK_RingBuffer
_HACK_debugDevWrite
```
No pertenecen a ninguno de los dos kexts de este análisis: no determiné a qué subsistema sirven.

**El catálogo de entitlements privados de un Apple Watch de 2020 incluye HomeKit y Siri completos:**
```
com.apple.private.homekit.cameraclips
com.apple.private.homekit.siri-audio-connection
com.apple.private.alloy.siri.phrasespotter
com.apple.private.alloy.siri.voiceshortcuts
```
HomeKit no es una función de la UI del Apple Watch en esta época. Lo más probable es que el framework de declaración de entitlements sea compartido a nivel de build entre iOS y watchOS, no que la función esté activa en el reloj (no verifiqué si hay código real detrás que los consuma).

**Una coincidencia de nombre que vale la pena señalar explícitamente para que nadie la lea mal:**
```
albert.apple.com/absinthe/session
albert.apple.com/absinthe/validation
```
Son endpoints reales de activación de Apple en el dyld cache de watchOS 6.3. "Absinthe" también es el nombre de una herramienta de jailbreak histórica de iOS 5, de 2012. Es coincidencia de nombre, no relación funcional: lo digo así de claro porque es el tipo de cosa que en un tuit sin contexto suena a otra cosa.

**Un producto cancelado en 2019 que sigue vivo, por completo, en un binario de 2020.** Entre [los kexts de batería/PMU](../paper/sec3/sec3-039-3-35-bateria-pmu-parametros-termicos-reales-y-una-curiosidad-historica.md) (`AppleARMPMU`, simple lector de parámetros térmicos de fábrica sin `UserClient`; `AppleC26Charger` y `AppleBCM59352Charger`, los dos sí con su propio cliente de userspace gateado por entitlement) apareció, por string, soporte de cliente completo para **AirPower**, el cargador inalámbrico multi-dispositivo que Apple anunció en 2017 y canceló en 2019 sin lanzarlo nunca. `AppleAirPowerCharger`, `AppleAirPowerMultiDevice`, un método literal `"Present AirPower Devices"`, con su propia `UserClient` dedicada para publicar y retirar dispositivos AirPower detectados. Todo eso sigue compilado y presente en un binario de producción de watchOS 6.3, un año entero después de que Apple cancelara el producto en público. Nadie lo sacó del build.

**Un codename de Siri sin más contexto:**
```
artifactory.siri.apple.com/libs-release-local/com/apple/csl/morphun/
```
"morphun", dentro de lo que parece ser "Core Siri Library". No encontré qué hace.

**Y el codename histórico que ya sabía, pero que vuelve a aparecer:** `eightball.apple.com/luna/...` sigue usando el nombre en clave **"Purple"** (el del iPhone original) para el subsistema WiFi, en un Apple Watch de 2017. Diez años después del primer iPhone, el codename seguía vivo en el código.

No encontré nombres propios de ingenieros identificables en ninguna búsqueda, ni fechas que contradigan la cronología de este texto.
