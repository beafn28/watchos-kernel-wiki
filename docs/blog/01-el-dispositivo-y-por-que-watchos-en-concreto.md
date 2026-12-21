## el dispositivo y por qué watchOS en concreto

`Watch2,3`, Apple Watch Series 2, 38mm, sin celular. Chip S2. La arquitectura del kernelcache de este dispositivo es ARMv7k — 32-bit, Thumb-2 — y usa el formato de prelink monolítico anterior a `MH_FILESET` que llegó con arm64e. Es, en la práctica, el kernelcache más antiguo que queda vivo en cualquier plataforma Apple todavía soportada en 2020, lo cual significa dos cosas: que casi nadie lo ha mirado en comparación con iOS, y que el tooling moderno no siempre lo soporta bien.

El dyld shared cache de este dispositivo usa el formato `dyld_v1`, la versión más vieja que existe. Las herramientas actuales de parseo de dyld cache (las que trae `ipsw`) no lo reconocen — error literal "invalid dyld_shared_cache magic". Para extraer binarios individuales de espacio de usuario hubiera hecho falta `dsc_extractor.bundle`, que solo viene con Xcode completo, no con las Command Line Tools que tenía instaladas. Esto bloqueó parte del análisis de espacio de usuario. Lo digo aquí y no lo escondo: es una limitación de tooling real, no una elección.

Lo que sí funcionó de principio a fin fue todo lo relacionado con el kernel: kernelcache, DeviceTree, los dos kexts de seguridad.
