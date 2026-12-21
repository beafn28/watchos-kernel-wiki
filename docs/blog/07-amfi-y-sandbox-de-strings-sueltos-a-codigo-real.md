## AMFI y sandbox: reversing de código

Hasta aquí todo el reversing de verdad había sido sobre dos kexts. Quedaban otros dos de los que solo tenía la versión de código fuente extraída por string. Les di el mismo tratamiento.

### AMFI: el parser de entitlements, confirmado paso a paso

*El detalle técnico completo está en [§3.15 del whitepaper](../paper/sec3/sec3-020-3-15-primer-reversing-de-codigo-real-de-amfi-y-sandbox-hasta-ahora-sol.md).*

`AppleMobileFileIntegrity-367.124.1` (watchOS 6.3) decompilado completo: 235 funciones, 110 con lógica real. La función que valida el blob de entitlements de un proceso (`0x806ad724`, 656 bytes) referencia directamente las strings de error ya conocidas, y el flujo es exactamente el que cabría esperar de un parser cuidadoso: primero dos límites de tamaño explícitos (mínimo 8 bytes, máximo poco más de 128KB) antes de tocar un solo byte del blob; después reserva memoria, copia, y null-termina a mano antes de pasarlo a un parser de plist/XML; si el resultado no es un diccionario, lo descarta con el mensaje de error exacto que ya tenía catalogado por string.

El dato que vale la pena anotar es un contraste, no un hallazgo aislado: **cero instancias** del patrón `trap-on-overflow` en todo el binario de AMFI. CoreTrust y AppleImage4 lo usan de forma sistemática: treinta y seis veces combinadas. AMFI, que recibe estructuras que esos dos kexts ya validaron antes de que le lleguen, no lo necesita con la misma intensidad. Es exactamente la diferencia que cabría esperar entre "parsear bytes de un formato binario no confiable desde cero" y "operar sobre algo que otro componente ya validó", y es agradable encontrar que el código se comporta como la arquitectura predice.

Dicho de otra forma: lo que AMFI decide, en el fondo, es si un proceso puede ejecutarse con una firma dada como válida y qué entitlements adicionales se le conceden: opera *después* de que CoreTrust/AppleImage4 ya validaron la criptografía, no la revalida desde cero. Más adelante, cuando por fin decompilé su función de parsing completa, resultó llamarse literalmente `AMFIUnserializeXML`: un deserializador de plist entero, no un recorte para entitlements, con una arquitectura deliberadamente iterativa que simula la pila de llamadas con una lista enlazada propia en el heap: una elección defensiva real, para que un plist anidado a propósito no pueda desbordar la pila del kernel. Por debajo, cuando necesita comprobar una cadena de confianza propia (distinta de la que valida CoreTrust), delega en `corecrypto` igual que los demás.

### sandbox: el motor del intérprete de bytecode SBPL, encontrado

Esto es lo más grande que encontré en todo este tramo del trabajo. Nunca se habían encontrado, en esta investigación, los nombres reales de los perfiles SBPL compilados: se compilan a bytecode binario antes de enlazarse, documentado como resultado negativo varias secciones atrás. Pero el **motor que ejecuta ese bytecode** sí se puede encontrar, y es una función de 7250 bytes, la más grande, con diferencia, de toda esta investigación, incluyendo cualquier función de CoreTrust o AppleImage4.

```c
uVar18 = *param_3;                           // cursor actual en el programa
uVar16 = param_2[1];                         // longitud total
if (uVar16 <= uVar18 + 1) goto <fin_programa>;
iVar26 = *param_2;
bVar3 = *(byte *)(iVar26 + uVar18 + 1);       // fetch: opcode en [base+cursor+1]
uVar27 = bVar3 & 0x7f;                        // opcode real = 7 bits bajos
if (0x44 < uVar27 - 1) goto <opcode_invalido>; // rango valido: [1, 0x45]
switch(uVar27) {
  case 1: ...
  case 2: ...
  ...
```

Es el patrón canónico de cualquier intérprete de bytecode: fetch de opcode con cursor, el bit alto del byte separado como flag independiente (consistente con la negación de filtros que soporta la sintaxis de SBPL), chequeo de rango antes de dispatchar, y un `switch` grande, que además tiene **cuatro sub-dispatches anidados** dentro de casos concretos, dos de ellos sobre pares de bytes de 16 bits consecutivos del propio programa.

Volví más tarde a cubrir el switch entero, los 69 casos. Dato que corrige lo que pensaba al principio: no eran "casos hasta el 0x3c": los 69 están ahí, simplemente no los había leído todos. Lo interesante no es el recuento, es el patrón que sale al verlos juntos: hay rangos enteros de casos consecutivos con el cuerpo **idéntico**: seis opcodes seguidos (`0x18`-`0x1d`) comparten un único tratamiento, y lo mismo pasa en otros cuatro grupos más. El compilador generó variantes de un mismo operador para distintos tipos de dato en vez de que fueran 69 operadores realmente distintos: el número real de cosas que este intérprete sabe hacer es bastante menor que 69.

Tres grupos de funciones externas aparecen una única vez en todo el motor, cada uno aislado a un rango de casos concreto: candidatos razonables a familias de operadores especializados (uno de los rangos cae en direcciones que podrían ser red o puertos, sin confirmar). El caso más complejo de todo el intérprete (`0x39`) tiene un patrón de lectura-modifica-escritura de un flag que no aparece en ningún otro sitio. El último caso válido (`0x45`) es el único que recibe el primer argumento de la función completa directamente: consistente con ser un operador terminal, el final de una evaluación.

Lo que sigue sin poder decir, con la misma honestidad de siempre: el nombre real de ningún operador en la sintaxis pública de SBPL. Tengo el comportamiento de cada uno, no su nombre: eso necesitaría símbolos que este binario no tiene.

Visto desde más arriba, lo que este motor hace es confinar a cada proceso a un conjunto de recursos permitidos (ficheros, red, IPC, entitlements) evaluando en tiempo real un programa ya compilado a bytecode, nunca reglas en texto plano, que es justo por qué no sobreviven nombres de perfil legibles pero sí sobrevive el contenido que esas reglas comparan (nombres de mach-service, entitlements completos). Y para su propia criptografía interna (HMAC, confirmado por las constantes de padding exactas de RFC 2104) no llama a `corecrypto` como hacen los demás: lo reimplementa a mano, vectorizado con NEON.

De paso, la función que inicializa el kext (localizada por xref al string `"mac_policy_register failed"`) revela algo que no se sabía: el kext registra **al menos cuatro políticas MAC distintas por nombre** al arrancar, no una política monolítica: compara el resultado de cada registro contra cuatro nombres de política distintos antes de asignarlo a su slot correspondiente. Y la función que libera un perfil usa primitivas atómicas de bajo nivel del propio kernel (`ExclusiveAccess`), no un lock estándar de IOKit, para desenlazar un nodo de una lista doblemente enlazada antes de liberarlo.
