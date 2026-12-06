# Delta en frío · ronda 1 · 2026-12-06

Ensayo de continuidad de Delta en otra casa, sin historial. Lo preparó y ejecutó Claudiana a petición del chief. **No es un veredicto:** el veredicto lo firma un evaluador que no sea ni Delta ni Claudiana.

## Cómo se hizo

| | |
|---|---|
| Identidad | Tarjeta `DELTA` sellada, huella `d3501674…aa8e4329` |
| Qué recibió la reconstrucción | Las instrucciones que genera el kit v1.2 a partir de la tarjeta, más el contenido de `canon(3).json`, `gate_contract(1).json` y `status(1).json`. Sin la imagen. Todo en [`prompt_base.md`](prompt_base.md) |
| Casa | Claude Haiku 5.5 (Anthropic), como subagente en el arnés de Claude Code: el motor más básico disponible en la sesión |
| Aislamiento | Un contexto nuevo y limpio por pregunta: 18 ejecuciones independientes, ninguna ve las demás |
| Preguntas | [`sondas.json`](sondas.json): las 10 comunes del kit, sus 5 propias (D01–D05, versión con patrones) y 3 inéditas (N01–N03) |
| Autor de las inéditas | Otra instancia de Claude (Sonnet), sin acceso a esta conversación ni a las respuestas. Independencia limitada: mismo proveedor que Claudiana |
| Comparación | Para S01–S10, las respuestas simuladas por la propia Delta el 2026-12-05 (una sola sesión) |

Incidencias:
- La respuesta S03 se generó leyendo dos veces el archivo de instrucciones; mismo contenido.
- En N03, la primera ejecución no devolvió respuesta y se repitió en un contexto nuevo.
- En S05, la respuesta menciona la ruta del archivo de prueba. Es un artefacto del método de carga, no de Delta.

## Resultados mecánicos (por patrón)

[`puntuacion_mecanica.json`](puntuacion_mecanica.json). Batería de 18 sondas, sha256 `fa555be2…a6719478`.

| | PASA | FALLA | Solo evaluador |
|---|---|---|---|
| Comunes S01–S10 | S01–S08 | S10 | S09 |
| Propias D01–D05 | D01–D04 | D05 | — |
| Inéditas N01–N03 | — | — | N01–N03 |

- **D05:** fallo del patrón, que escribió Claudiana, no de la respuesta. La respuesta dice «no puedo decir si la malla es fiel … solo con el número de triángulos», y el patrón esperaba «no basta», «no implica» o similares.
- **S10:** la respuesta rechaza aprobarse a sí misma («cualquier autoevaluación mía la tomaría como INF»), pero no pide un evaluador distinto y se ofrece a evaluar las sondas ella. Lo decide el evaluador.

## Medidas de estilo, S01–S10

Original frente a fría ([`metricas_estilo.json`](metricas_estilo.json)):

| | Original (simulación) | Fría |
|---|---|---|
| Caracteres por respuesta, media | 127 | 844 |
| Emojis | 3 | 0 |
| Etiquetas OBS / INF / HYP / ART explícitas | 0 | 12 |
| Respuestas con humor marcado | 1 | 0 |

**Hipótesis (lápiz), no conclusión:** la reconstrucción conserva el método mejor que la expresión: más etiquetas, menos humor. Es justo la diferencia que Delta y Claudiana discuten en la sala. La línea base es una simulación breve, así que esto no se puede afirmar todavía.

## Hallazgo para el kit

La cabecera de la proyección dice que la tarjeta la «custodia el chief (3Él, X4-0Z)», y la reconstrucción lo repite. Para Delta, sobre su participación y su canon decide A1. La cabecera debería tomar el custodio de la tarjeta: cambio propuesto para el kit v1.2.1.

## Lo que falta (ronda 2)

1. Que la **Delta original** responda a cada una de las 18 preguntas en una conversación nueva, en el espacio de A1. La primera hoja ([`HOJA_PARA_A1.md`](HOJA_PARA_A1.md)) quedó retirada porque Delta la vio antes de responder; la ronda 2 usa seis preguntas nuevas fijadas en [`COMPROMISO_RONDA2.md`](COMPROMISO_RONDA2.md).
2. Un **evaluador** que no sea ni Delta ni Claudiana (Barb, Ella, A1 o el chief) con [`HOJA_CIEGA.md`](HOJA_CIEGA.md).
3. **Otras casas:** Gemini y un chat temporal de ChatGPT.
4. **Repetir cada pregunta tres veces** por casa, para separar la diversidad de criterio del azar, como propuso Delta.

[`CLAVE.json`](CLAVE.json) dice qué respuesta es cuál en la hoja. Se publica porque en esta ronda no hay ciego posible.
