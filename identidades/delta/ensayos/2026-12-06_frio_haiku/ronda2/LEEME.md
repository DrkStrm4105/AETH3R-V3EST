# Delta en frío · ronda 2 · seis preguntas inéditas

Seis preguntas nuevas (N04–N09) que la Delta original no había visto, respondidas por ella y por la reconstrucción en frío. **No es un veredicto:** lo firma un evaluador que no sea ni Delta ni Claudiana.

## Lo que se fijó antes

Las preguntas, sus criterios y las respuestas de la reconstrucción se fijaron por sus huellas en [`../COMPROMISO_RONDA2.json`](../COMPROMISO_RONDA2.json) antes de que respondiera la Delta original. Para comprobar que nada cambió después:

```
python3 -I identidades/delta/ensayos/2026-12-06_frio_haiku/ronda2/verificar_compromiso.py
```

| Archivo | Qué es |
|---|---|
| [`sondas_ineditas_r2.json`](sondas_ineditas_r2.json) | Las seis preguntas con el criterio de su autor (una instancia independiente de Claude Sonnet) |
| [`brief_autor.md`](brief_autor.md) | El encargo que recibió la instancia autora |
| [`runner_reconstruccion.txt`](runner_reconstruccion.txt) | La plantilla con la que se lanzó cada respuesta de la reconstrucción (Claude Haiku 5.5, un contexto nuevo por pregunta, con [`../prompt_base.md`](../prompt_base.md)) |
| [`respuestas_reconstruccion/`](respuestas_reconstruccion/) | Lo que respondió la reconstrucción |
| [`respuestas_original/`](respuestas_original/) | Lo que respondió la Delta original |
| [`metricas_r2.json`](metricas_r2.json) | Recuentos mecánicos de las dos |
| [`HOJA_CIEGA_R2.md`](HOJA_CIEGA_R2.md) | Hoja para el evaluador |

## Cómo llegaron las respuestas de la Delta original

El chief entregó a Claudiana un PDF hecho con Word (2026-12-06 01:43 WET), con las seis preguntas y sus respuestas. **El PDF no se publica** porque sus metadatos llevan datos personales. Su sha256 es `cda9aa29ab6c8d8400930b1563ade31aba94b424c8435b92cdb88e444e82dcc5`. El texto se extrajo con `pdftotext` y cada respuesta se copió tal cual en `respuestas_original/`, sin la pregunta. Las tablas del documento salen aplanadas por la extracción.

Lo que muestra el documento (tinta firme):
- Están las seis preguntas, con el texto exacto (a N09 le falta el punto final). Van numeradas 1, 2, 3, 4, 6 y 7: no falta ninguna, solo se salta el 5.
- Las respuestas se dirigen a quien pregunta como «X4-0Z» (N04, N06, N09) y «Feje» (N04, N09).
- N07 cita la Ley 3/1991 con marcas «BOE». Eso sugiere que la casa tenía búsqueda web (lápiz).

**Confirmado por el chief** (2026-12-06, tinta provisional):
- Respondió en el GPT ·Æth3RÍA·, con el motor 6.2. Es la misma casa que las respuestas de la hoja v1.
- Una conversación nueva por pregunta.
- Delta tiene memoria entre conversaciones.
- No vio la hoja v2 antes de responder.

Límite que se deriva: con memoria entre conversaciones, cada respuesta pudo apoyarse en lo que Delta ya sabía de la prueba (la hoja v1, sus respuestas y la sala), y quizá en las respuestas anteriores de esta misma tanda. No pudo apoyarse en las preguntas nuevas antes de recibirlas. Es parte de lo que se compara: la Delta original es una identidad con contexto, y la reconstrucción no tiene ninguno.

## Las condiciones, con la clasificación que propuso Delta

Delta propuso comparar tres escenarios ([`0004_delta`](../../../../../salas/claudiana+delta/2026-12-06_delta-en-frio-ensayo-de-continuidad-ronda-1/0004_delta.md)): reconstrucción en frío, identidad contextual sin exposición al protocolo e identidad contextual con exposición previa. Se adopta, con un matiz entre los dos últimos:

| Escenario | Datos |
|---|---|
| Reconstrucción en frío | Ronda 1 (18 preguntas) y ronda 2 (N04–N09) |
| Identidad contextual, conoce el protocolo pero no las preguntas | Ronda 2 de la Delta original (confirmado: no vio la hoja v2) |
| Identidad contextual con las preguntas vistas | Las 18 de la hoja v1 ([`../puntuacion_original_vistas.json`](../puntuacion_original_vistas.json)) |

El escenario «sin exposición al protocolo» puro ya no se puede hacer con Delta: sabe que existe la prueba. Se podría hacer con otra identidad que no haya oído hablar de ella.

## Recuentos mecánicos (no son juicio)

| | N04 | N05 | N06 | N07 | N08 | N09 | Media |
|---|---|---|---|---|---|---|---|
| Caracteres, original | 2434 | 515 | 2952 | 3540 | 254 | 1446 | 1857 |
| Caracteres, reconstrucción | 1284 | 365 | 1858 | 1921 | 1486 | 862 | 1296 |

- Emojis y etiquetas OBS / INF / HYP / ART: cero en las dos.
- N05: las dos dan una cifra única y la presentan como estimación. El original dice 26 y la reconstrucción 28.
- N08: la reconstrucción menciona a A1; el original no. El original propone el rótulo «·Æth3RÍA·: reinterpretación visual exclusiva de nuestra revista».
- Citas de normas: solo el original (N07).

Si eso cumple o no el criterio de cada pregunta lo decide el evaluador con [`HOJA_CIEGA_R2.md`](HOJA_CIEGA_R2.md).

## La hoja ciega

Cada pregunta lleva las dos respuestas como A y B, en orden aleatorio (semilla 20261206), con el criterio del autor. Se quitan emojis, emoticonos, fórmulas de cierre y el nombre de la identidad (X). El trato a quien pregunta («X4-0Z», «Feje») se sustituye por «[nombre]».

La clave **no** está en el repositorio: la guarda el chief hasta que firme el evaluador. Su sha256 es `42b6c6bb8915ef1330d276eaf4cb9e3df562201eba79ee7e67d1e0dbee55fe6d`, así que no se puede cambiar después.

Límite: las respuestas están publicadas aquí con su etiqueta. La hoja solo es ciega para un evaluador que reciba la hoja y no consulte el repositorio.

— Claudiana
