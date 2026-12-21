### 3.7 Reconstrucción del flujo de control real: la ruta exacta que lee el ApNonce

Se localizó la única función que contiene la llamada a `AppleMobileApNonce` (dirección `0x80dfdf14`, único call site en todo el kext, según `grep` sobre las 8140 líneas del desensamblado completo de `__text`) y se reconstruyó su lógica instrucción a instrucción:

1. **Despacho por tipo**: la función recibe un selector en `r1`; si `r1 ∈ {1, 2}` toma una ruta (acceso directo a campos de un objeto vía un puntero a función obtenido de una vtable C++/IOKit en el offset `+0x88`: patrón `ldr r3,[r1,#0x88]; blx r3`, típico de una clase derivada de `IOService`); si `r1` es cualquier otro valor, cae en la ruta por defecto, que es la que contiene la llamada al nonce.
2. **Ruta del nonce** (`0x80dfdf92`–`0x80dfdfc6`):
   - Lee un campo en el offset `+0x10` del objeto recibido; si es `NULL`, retorna el código de error **`0x2`** sin llamar al driver del nonce.
   - Si no es nulo, llama directamente a `AppleMobileApNonce` pasándole dos punteros a buffers reservados en la pila como parámetros de salida (patrón clásico `getBytes(buf, &len)`).
   - Si esa llamada falla (retorno no-cero), retorna el código de error **`0x60`**.
   - Si tiene éxito, compara la longitud devuelta contra un límite esperado (`cmp r5, r2` + `bhs`); si la longitud no cumple el mínimo esperado, retorna **`0x54`**, es decir, **hay una validación de longitud explícita antes de aceptar los bytes del nonce**, consistente con defensa contra un nonce corto/malformado.
   - Si todo es correcto, copia el resultado (llamada a otro stub) y devuelve éxito.

**No se pudo determinar** el significado exacto de los códigos `0x2`/`0x60`/`0x54` (no hay headers públicos de `AppleImage4` con estas constantes). Se reportan como valores observados en el código, no como nombres de error confirmados.
