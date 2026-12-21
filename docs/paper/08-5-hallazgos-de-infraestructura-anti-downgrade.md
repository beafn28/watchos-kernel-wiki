## 5. Hallazgos de infraestructura: anti-downgrade

Propiedades nuevas en el DeviceTree de 2020, ausentes en 2017: `mobiledevice-min-ver`, `mobiledevice-beta-min-ver`. Confirma con evidencia directa (no de memoria) que el cierre de la ventana de downgrade de firmware antiguo es política explícita codificada en el propio device tree, no solo práctica operativa de Apple.

**Valor real verificado:** ambas propiedades tienen el valor `1170` (nodo `/product`). Es un umbral numérico de versión mínima — probablemente un contador de epoch/build interno de Apple para anti-rollback. **No se pudo confirmar a qué build público corresponde exactamente** `1170` sin una tabla de referencia de epochs internos de Apple; se reporta el dato crudo verificado sin interpretación especulativa.

**Otros datos confirmados del nodo `/product`:** `product-description = "Apple Watch Series 2 38mm"` (confirmación textual directa del modelo), `public-key-accelerator = 1` (acelerador criptográfico de clave pública en hardware), `single-stage-boot = 1` (arquitectura de arranque de una sola etapa, coherente con la simplicidad del chip S1P frente a generaciones posteriores).
