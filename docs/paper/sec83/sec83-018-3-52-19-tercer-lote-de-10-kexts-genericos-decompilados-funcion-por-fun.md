### 3.52.19 Tercer lote de 10 kexts "genéricos" decompilados función por función: SPI/I2C/GPIO/DMA/USB interno

Mismo método que [§3.52.18](/paper/sec83/sec83-017-3-52-18-barrido-de-profundidad-total-del-catalogo-segundo-lote-de-10-k.md), aplicado a los 10 siguientes del bucket de descarte. **Resultado: 10/10 confirmados como infraestructura genérica sin `UserClient`/`externalMethod`/`IOExternalMethodDispatch` — pero en 5 de los 10, el número real de clases `OSMetaClass` instanciadas es mayor de lo que sugerían los strings**, corrigiendo un subconteo sistemático del triage inicial (que solo contaba strings, no constructores reales):

- **`AppleSamsungSPI`** (24.576 B): 2 clases (`AppleSamsungSPIController`, `AppleSamsungSPIControllerStats`). DESCARTE confirmado.
- **`AppleHIDTransportMux`** (24.576 B): 2 clases (`AppleSPUHIDDeviceMux`, `AppleHIDTransportMux`); función mayor valida 2 punteros de entrada no-nulos antes de operar. DESCARTE confirmado.
- **`AppleARMPL080DMAC`** (24.576 B): 1 clase; función mayor reserva 2.176 B de pila, consistente con estado de 8 canales DMA. DESCARTE confirmado.
- **`AppleUSBCommon`** (20.480 B): **5 clases reales, no 2** (`AppleUSBRequestPool`, `AppleUSBRequest`, `AppleUSBRequestCompleter`, `AppleUSBDescriptor`, `AppleUSBDescriptorCache`). DESCARTE confirmado, más estructura interna de la esperada.
- **`AppleS5L8940XI2C`** (20.480 B): 1 clase, `_unjamBus` real. DESCARTE confirmado.
- **`AppleMAX98726Audio`** (20.480 B): 1 clase, patrón de init idempotente. DESCARTE confirmado.
- **`AppleInterruptController`** (20.480 B): **2 clases, no 1** (incluye `AICInterruptTimestampFunction`, invisible solo por strings); detección de "interrupt storm". DESCARTE confirmado.
- **`AppleS5L8960XGPIOIC`** (20.480 B): **3 clases, no 1** (`AppleS5L8960XGPIOIC`, `AppleS5L8960XGPIOFunction`, `AppleS5L8960XGPICFunction`). DESCARTE confirmado.
- **`AppleT8002PMGR`** (20.480 B): 1 clase, pero **la única de las 30 kexts de [§3.52.18](/paper/sec83/sec83-017-3-52-18-barrido-de-profundidad-total-del-catalogo-segundo-lote-de-10-k.md)-19 con una rutina aritmética propia no trivial**: cálculo de razón de frecuencias de reloj vía count-leading-zeros (`clz r6,r1`/`clz r5,r3`/`subs`/`cmp #0x20`), típico de divisor de PMGR — no boilerplate genérico, aunque sigue sin `UserClient`.
- **`AppleUSBHostCompositeDevice`** (20.480 B): **3 clases, no 1** (incluye `IOSortableConfigurationDescriptor`, `IOConfigurationDescriptorOrderedSet`); `ConfigureDevice` real sobre descriptores USB compuestos vía llamada virtual a un slot de vtable grande (offset `0x398`, ≈ slot 230, consistente con `IOUSBHostDevice`).

**Conclusión: el veredicto de descarte (sin `UserClient`) se sostiene para los 10, ahora con evidencia de desensamblado real en vez de solo conteo de strings — pero la premisa "genérico por nombre = sin código propio" vuelve a resultar parcialmente falsa**, igual que en [§3.52.18](/paper/sec83/sec83-017-3-52-18-barrido-de-profundidad-total-del-catalogo-segundo-lote-de-10-k.md): 24 clases C++ reales confirmadas con nombre en este lote, varias no visibles en el triage original por strings.
