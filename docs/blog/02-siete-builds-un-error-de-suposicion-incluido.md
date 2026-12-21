## siete builds, un error de suposición incluido

| build | versión | fecha | rol |
|---|---|---|---|
| 14V753 | 3.2.3 | jul 2017 | línea base, sin hardening |
| 15R372 | 4.0 | sep 2017 | sin cambios de seguridad relevantes |
| 15T212 | 4.3 | mar 2018 | último build confirmado sin CoreTrust/Image4 |
| 16R364 | 5.0 | sep 2018 | primer build con el hardening completo — el que se reversó a fondo |
| 16U693 | 5.3.9 | nov 2020 | descargado, descartado |
| 17U203 | 6.2.9 | nov 2020 | predecesor real de 6.3 |
| 17U208 | 6.3 | dic 2020 | parchea CVE-2020-27951 |

Todos descargados de fuentes públicas (CDN de Apple, archive.org) con hash SHA-256 verificado contra appledb.dev antes de tocar nada.

El build 5.3.9 se descargó asumiendo, sin comprobarlo, que era el último disponible antes de la rama 6.x para este modelo. Era falso — existen builds 6.0 a 6.2.9 para `Watch2,3`. Lo detecté yo mismo al consultar la base de datos con más cuidado, lo corregí, y lo dejo escrito aquí porque es exactamente el tipo de error que se comete trabajando rápido y bajo presión de tiempo, y prefiero que quede visible a que desaparezca de la narrativa final.
