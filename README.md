# watchOS Kernel Wiki

Ingeniería inversa del kernel XNU y sus kexts en watchOS. Objetivo del proyecto: una wiki por modelo y build de Apple Watch, no de uno solo.

**Estado real de cobertura**: hoy solo hay un modelo/build cubierto, watchOS 6.3 en Apple Watch Series 2 (`Watch2,3`), dispositivo propio del investigador. 162/162 kexts del catálogo identificados a nivel de clases `OSMetaClass` y superficie IPC; un subconjunto, documentado explícitamente sección por sección, recibió además decompilación función por función. Otros modelos, chips y builds quedan fuera por ahora.

**Lo que falta, explícito**: todo el análisis aquí es estático, sobre el kernelcache y los kexts extraídos del firmware público. No hay verificación dinámica en el dispositivo real (ejecución, tracing, fuzzing, ni confirmación de los candidatos abiertos conectando el reloj). Eso es trabajo pendiente, no hecho todavía.

## Ética

Ningún hallazgo se presenta como vulnerabilidad confirmada salvo que se indique explícitamente. Ver [§0](docs/paper/03-0-etica-de-investigacion-responsible-research.md).

## Licencia

CC BY-NC-SA 4.0. Ver [LICENSE](LICENSE).
