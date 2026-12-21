# reversing coretrust y appleimage4 en un apple watch series 2

*Ver también: [Mapa de arquitectura](/architecture.md).*

dispositivo propio, firmware público, sin jailbreak. Esto sale de sentarme con `ipsw`, `otool`, `capstone` y Ghidra (headless y luego con interfaz gráfica) sobre siete builds de watchOS, desde 3.2.3 (2017) hasta 6.3 (2020), y de decompilar completas las 235 funciones de los dos kexts de seguridad del kernel: `CoreTrust` (54 funciones) y `AppleImage4` (181 funciones).

No hay 0-day. Hay una CA de test metida en un kext de release que nadie más parece haber documentado, dos OIDs de Apple que no están en ningún registro público, una clase IOKit confirmada por constructor que tampoco había visto documentada para este dispositivo, y un mapa bastante completo de cómo watchOS pasó, en seis meses de 2018, de no tener validación de firma independiente a tenerla.

Todo lo que sigue distingue tres cosas: lo que está confirmado por código, lo que es una interpretación razonable sin confirmar, y lo que se intentó y no salió. Esa distinción se mantiene todo el texto, porque es la única forma honesta de escribir esto.

---
