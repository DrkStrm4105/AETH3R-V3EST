# fuentes/ — originales del GPT, solo lectura

Aquí va lo que se copia del editor del GPT, tal cual, sin retocar:

- `instrucciones.md` — el texto literal de «Instrucciones», pegado entero. Sin arreglar erratas: es el original.
- `conocimiento/` — cada archivo de conocimiento descargado, con su nombre original.
- `acciones/` — el esquema OpenAPI de cada acción, si las tiene. **Sin la clave ni el token de autenticación**: solo anota el tipo (ninguna, clave de API, OAuth).
- `reentrada_protocolo.md` — copia de `stele/REENTRADA_PROTOCOLO.md` (ya incluida).
- `capturas/` — capturas de la pestaña Configurar, si quieres prueba visual.

Una vez sellada la tarjeta, estos archivos no se tocan: `sellar.py` detecta cualquier cambio y se detiene.
