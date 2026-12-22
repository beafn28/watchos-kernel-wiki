# Ingeniería inversa del kernel de watchOS: hardening y un CVE de 2020 en el Apple Watch Series 2 (2017-2020)

*Ver también: [Inicio](index.md) para el contexto del dispositivo y la motivación, y el [Mapa de arquitectura](architecture.md).*

**Estado: borrador de trabajo, en progreso y verificado incrementalmente**

## Qué es este documento y cómo se construyó

El análisis es estático de principio a fin: se trabaja directamente sobre el kernelcache y los kexts extraídos de firmware público de Apple, descargado con `ipsw` y examinado con `otool`, `capstone` y Ghidra, en modo headless primero y con interfaz gráfica después para los binarios que lo justificaban.

El corpus cubre siete builds de watchOS, desde 3.2.3 (2017) hasta 6.3 (2020), lo que permite tratar el software del dispositivo como un objeto que cambia en el tiempo en vez de como una fotografía estática: se puede fechar con precisión cuándo se introdujo cada componente de seguridad, cuándo se retiró cada driver heredado, y correlacionar esos cambios con las propias notas de versión públicas de Apple.

El núcleo del trabajo son `CoreTrust` y `AppleImage4`, los dos kexts que validan la firma de todo lo que el kernel ejecuta: las 235 funciones de ambos (54 y 181 respectivamente) están decompiladas en su totalidad, no solo las que parecían relevantes a primera vista. A partir de ahí el análisis se extiende al resto del catálogo de watchOS 6.3: los 162 kexts quedan identificados y catalogados (clases `OSMetaClass` reales y superficie IPC expuesta vía `IOUserClient`), pero no todos con el mismo nivel de profundidad. Un subconjunto adicional, documentado explícitamente sección por sección, recibió decompilación función por función igual que los dos núcleos de seguridad; el resto se verificó por presencia de símbolos y strings de depuración, suficiente para descartar o priorizar, pero sin leer su lógica interna. Cada sección del documento declara en qué nivel de los tres se encuentra el componente que trata, para que la profundidad real del análisis sea verificable y no se dé por supuesta.

## Cómo está escrito

El documento distingue en todo momento tres niveles de certeza: lo que está confirmado directamente por código decompilado, lo que es una interpretación razonable mientras no se demuestre lo contrario, y lo que se intentó y no llegó a resolverse. Esa distinción no es un detalle de estilo: es la única forma honesta de presentar un trabajo de este tipo, y por eso cada hallazgo relevante indica explícitamente en cuál de los tres niveles se encuentra. Ningún candidato de seguridad se presenta como vulnerabilidad confirmada salvo que el propio texto lo diga de forma explícita; el criterio completo y las limitaciones del análisis estático están en [§0, Ética de investigación](paper/03-0-etica-de-investigacion-responsible-research.md).
