### 3.3 Nota metodológica: el número de versión de un kext NO es fiable

Verificado con doble método (regex de ventana + parser de límites de `<dict>` correctamente anidados, resultados contrastados manualmente byte a byte):

| Kext | Versión 2017 | Tamaño binario 2017 | Versión 2020 | Tamaño binario 2020 | Δ tamaño |
|---|---|---|---|---|---|
| `AppleMobileFileIntegrity` (AMFI) | 1.0.5 | 122,880 B | **1.0.5 (igual)** | 69,632 B | **−43%** |
| `security.sandbox` | 300.0 | 516,096 B | **300.0 (igual)** | 794,624 B | **+54%** |
| `kec.corecrypto` | (sin declarar) | 266,240 B | 1.0 | 348,160 B | +31% |

AMFI y sandbox mantienen el mismo string de versión en builds separadas por 3 años, pero su tamaño de binario compilado cambió sustancialmente — evidencia de reescritura real de código que el versionado declarado no refleja. Implicación práctica: cualquier fingerprinting de versión de watchOS basado solo en strings de versión de kext es engañoso.
