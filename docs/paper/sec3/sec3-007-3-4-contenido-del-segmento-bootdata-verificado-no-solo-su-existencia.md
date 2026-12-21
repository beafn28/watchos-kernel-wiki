### 3.4 Contenido del segmento `__BOOTDATA` (verificado, no solo su existencia)

El contenido del segmento en la imagen estática de firmware (6.3) es **100% ceros** (0 bytes no-cero de 98,304). Esto es coherente con su función: es un segmento reservado que el bootloader (iBoot) rellena en tiempo de arranque real (ej. nonce de verificación, manifiesto de boot), cuyo contenido real solo existe en RAM durante el arranque — nunca en la imagen de firmware estática que se analiza aquí. Se documenta para que quede claro que no se "encontró" nada oculto ahí: es zero-fill por diseño.
