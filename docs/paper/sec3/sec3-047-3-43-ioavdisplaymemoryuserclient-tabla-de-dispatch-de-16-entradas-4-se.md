### 3.43 `IOAVDisplayMemoryUserClient`: tabla de dispatch de 16 entradas, 4 selectores con validación real confirmada, el resto delega

#### Tabla de dispatch y los 3 primeros handlers

`IOAVDisplayMemoryUserClient` (`IOAVFamily`, classSize `0x88`), gateado por el entitlement `com.apple.private.ioavfamily.user-access-displaymemory`. **Tabla `IOExternalMethodDispatch` real localizada**: 16 entradas contiguas en `0x80db239c`–`0x80db24c8`, mismo stride de 20 bytes ya confirmado en otros `UserClient` de este documento.

![la tabla `IOExternalMethodDispatch` real de `IOAVDisplayMemoryUserClient`, con sus punteros de función ya resueltos a direcciones de código](../../assets/img/ghidra_real_ioavfamily_dispatch_table.png)

Decompilados primero los 3 handlers de firma más interesante (`structOut=272`/`structIn=272`/`scalarIn=0`): **todos son delegación pura** hacia un objeto interno vía vtable (`ldr r0,[r0,#0x7c]` → `ldr.w ip,[objeto,#0x488]` → `bx ip`), el mismo patrón arquitectónico ya documentado para `AppleImage4UserClient` ([§3.12](sec3-018-3-12-segunda-tanda-resolucion-del-oid-pendiente-los-14-llamadores-de-l.md)) y `FairPlayIOKitUserClient` ([§3.23](sec3-027-3-23-fairplay-lskd-los-binarios-mas-silenciosos-de-toda-la-sesion-y-un.md)): el `UserClient` es solo la puerta de entrada, la lógica real vive en un objeto interno sin nombrar. Ninguno de los 3 handlers contiene directamente la aritmética de validación de rango/offset sobre memoria (son demasiado cortos, 8-60 instrucciones).

#### Cobertura completa de los 16 selectores

Un gotcha técnico real: 8 de las 16 direcciones de función (selectores 0–7) no estaban reconocidas como funciones por el análisis automático de Ghidra (ni en `LC_FUNCTION_STARTS`), pese a ser código Thumb real y válido (confirmado con capstone, prólogo estándar). Hubo que forzar el contexto de registro `TMode=1` y crear la función manualmente dirección por dirección antes de poder decompilar.

Con los 16 resueltos, aparecen dos pares de selectores con validación explícita y correcta:

- **Selectores 0/1** (`0x80d88bbc`/`0x80d88d1c`): el 0 es un setter de campo 0–7 con rechazo explícito si está fuera de rango; el 1 acota un índice escalar a `<8` **antes** de usarlo para indexar un array (`piVar6[uVar7+0xab] = uVar8`) — un bound-check de índice de array explícito.
- **Selectores 10/11** (`0x80d89534`/`0x80d89700`, structIn=35): gate de validación de campo dentro del propio shim de `externalMethod` — `if (*(byte*)(puVar10+5) < 0x1d) { handler interno } else { valor por defecto }`. Un byte en offset+5 del struct de entrada se valida contra 29 antes de reenviar el puntero al handler, sin llamarlo siquiera si falla.

Los selectores 2, 3, 4, 8 y 9 siguen delegando sin chequeo visible en el shim, por el mismo límite estructural del objeto interno sin símbolos.

#### Veredicto

Cobertura de la tabla completa (16/16). Sin vulnerabilidad confirmada en ningún selector: los que validan lo hacen correctamente; los que no, dependen del objeto interno no resoluble con los símbolos disponibles en este binario — mismo límite estructural ya documentado para el objeto `+0x348`/`+0x88` de `AppleImage4`, no por falta de intento. No hay evidencia de que se confíe en un offset/tamaño de userspace sin pasar por ese objeto, pero tampoco se puede confirmar que lo valide correctamente. (Autocorrección: una hipótesis propia sobre una función intermedia que parecía un gate de privilegio resultó ser solo logging/trace con filtrado por nivel, no un chequeo de seguridad.)

#### Cómo funciona internamente

`IOAVDisplayMemoryUserClient` es la puerta de entrada desde userspace a "memoria de display": con alta probabilidad, acceso a buffers de framebuffer/superficie para procesos con el entitlement privado `com.apple.private.ioavfamily.user-access-displaymemory` (típicamente un proceso de sistema como el compositor de pantalla, no apps de terceros). Sigue un patrón ya visto en este documento: una tabla `IOExternalMethodDispatch` de 16 entradas donde cada selector es un shim corto que, en la mayoría de los casos, reenvía los argumentos a una vtable de un objeto interno (`this+0x7c`) sin tocarlos — la lógica real vive en ese objeto, no en el `UserClient`. Dos pares de selectores sí hacen trabajo real en el propio shim: el selector 0/1 acota un campo/índice a 0-7 antes de usarlo, y los selectores 10/11 comprueban un byte del struct de entrada contra el límite 29 antes de reenviar el puntero al handler interno; si falla, ni se invoca. El flujo típico: proceso con entitlement → `IOConnectCallMethod` con el selector → shim de validación (si aplica) → llamada virtual al objeto interno sin nombre, que traduce el pedido a acceso de memoria de framebuffer.
