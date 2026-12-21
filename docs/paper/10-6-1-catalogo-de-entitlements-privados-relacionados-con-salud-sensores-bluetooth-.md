## 6.1 Catálogo de entitlements privados relacionados con salud/sensores/Bluetooth (watchOS 6.3)

Extraídos directamente de la tabla de strings del dyld_shared_cache (677 entitlements `com.apple.private.*` en total). Destacan por su granularidad:

- **SensorKit a nivel de sensor crudo:** `SensorKit.ECG`, `SensorKit.PPG` (fotopletismografía), `SensorKit.heart.rate`, `SensorKit.elevation.rawpressure`, `SensorKit.onWristDetailedState`, `SensorKit.fallstatistics`, `SensorKit.pedometer.stridecalibration` — acceso a datos biométricos muy específicos a nivel de entitlement.
- **Entitlements con nombre de alto impacto potencial:** `healthkit.authorization_bypass`, `healthkit.read_authorization_override`, `healthkit.write_authorization_override`, `healthkit.authorization_manager`. **Nota de rigor:** solo se verificó la existencia del string en el binario, en un clúster junto a otros entitlements de HealthKit — no se pudo confirmar semántica ni comportamiento en tiempo de ejecución (bloqueado por la misma limitación de extracción de binarios individuales, ver §1). Un entitlement de este tipo solo es utilizable por binarios firmados por Apple con ese entitlement concedido explícitamente; su presencia no implica que sea abusable por terceros.
- Nuevo codename interno detectado: `healthkit.zeppelin` (función desconocida, agrupado junto a `healthkit.obliteration` y `healthkit.healthlite`).
