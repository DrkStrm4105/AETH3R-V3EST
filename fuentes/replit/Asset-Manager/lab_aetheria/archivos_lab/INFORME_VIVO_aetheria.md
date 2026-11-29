# INFORME VIVO — Estado del corpus

> Informe vivo (live report): estado actualizable, NO informe final. Los hand-offs
> fechados son actas históricas; no representan por sí solos el estado actual.

## Estado actual (2026-10-04)

- Suite completa del paquete: 96 pruebas aprobadas.
- Corridas del caso antipodal, M_off, N=3 y firma de 4 cámaras: B3 da 5 clases frente a 14 esperadas; B5=63, B7=172, B11=666, B13=1099 y B17=2457.
- Las cinco bases B5, B7, B11, B13 y B17 confirman la fórmula en esos casos finitos; esto no demuestra el enunciado para todos los primos p≥5.
- No se encontró un corpus de aplicaciones de protocolos con etiquetas de referencia independientes. La calibración A/B/C/D no se ha ejecutado y sus umbrales siguen siendo exploratorios.
- El vector A/B/C/D del snapshot se construye con valores suministrados por el generador para una demostración; no es una medición empírica sobre un corpus validado.
- El sello original S-Antipodal-01 registra ámbito B11/B13 y un falsador redactado como “en cualquier base”. La STELE posterior acota el régimen a p≥5 y trata B3 por separado. Como B3 falla, queda pendiente aclarar si estaba fuera del régimen preregistrado; no cambiar el sello hasta resolverlo.
- El generador representa S-Old-01 como demotado en el snapshot, pero esa instancia no está registrada como entrada en el archivo físico del cementerio. No contarla como archivo persistido.

## Estado de los registros vivos

- `mural_sellos.md` conserva el registro histórico de S-Antipodal-01; los resultados B5, B7 y B17 de esta auditoría son evidencia adicional, no una ampliación retroactiva de su ámbito.
- `CEMENTERIO_HIPOTESIS_aetheria.md` es la fuente persistente de hipótesis demotadas. Mantenerlo separado de estados de demostración creados solo al generar el snapshot.
- Los hand-offs fechados conservan lo que estaba abierto en esas sesiones; no se reescriben como estado actual.

## Pendientes declarados

- Resolver con firma del usuario la interpretación del ámbito/falsador de S-Antipodal-01 frente a B3.
- Elegir un único dominio inicial para calibrar A/B/C/D y localizar un corpus real con etiquetas independientes.
- Preregistrar unidad de análisis, definiciones observables de las 18 métricas, referencia para A/B/C/D, partición de calibración/evaluación, falsadores y criterios de aceptación.
- Mantener los umbrales actuales como exploratorios hasta completar una evaluación reproducible en datos no usados para ajustarlos y obtener la firma del usuario.

## Hand-offs declarados

- Consultar el HANDOFF_SESION más reciente como registro histórico, no como estado vivo.