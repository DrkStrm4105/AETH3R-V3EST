# Anexo local — bases pares en la bola unitaria

## Estado y alcance

Anexo experimental solicitado por el usuario. Corrida local determinista y finita; sin sello nuevo ni promoción.
No acredita sincronización con el corpus canónico de Windows. El reloj del sistema no fija vencimientos del Lab.
Evaluador: Replit Agent, expuesto a la conversación; independencia no acreditada.

Se interpreta «los demás pares» como bases pares. Hipótesis operacional: «las bases pares permanecen en un único octante».
Falsador fijado en el script antes de ejecutar: una base par ocupa más de un octante abierto con representantes centrados.
No es un preregistro externo. No se altera retrospectivamente la hipótesis después de ver los resultados.

## Contrato de representación

- X: todos los triples de (Z/nZ)³ en las trece bases enumeradas.
- Π: signos y conteos de las posiciones obtenidas con la transformación radial real de la vista.
- F: tres convenciones de representantes, normalizadas a [-1,1]³.
- G: no se afirma invariancia de octante. Se comprueba la negación modular como involución por conteo de puntos fijos.
- 𝒯: enumeración exhaustiva de cada conjunto finito; semilla no aplicable, sin aleatoriedad.
- d, ε: norma euclídea para radio; tolerancia 10⁻¹². Detección de colisiones a diez decimales.
- A: signos estrictos para octantes abiertos; puntos con coordenada cero separados, sin asignación arbitraria.
- κ: no aplicable; closure_status: none.

No negativo: a ∈ {0,…,n−1}, u=a/(n−1).
Centrado positivo: c=a si a≤⌊n/2⌋; en otro caso c=a−n, u=c/⌊n/2⌋.
Centrado negativo: para n par se elige −n/2 en vez de +n/2; los demás residuos no cambian.
En todos los casos f(u)=u·‖u‖∞/‖u‖₂ y f(0)=0.

El mapeo no cambia los signos ni preserva volumen. Los estados no se duplican.
Las bases compuestas se calculan como anillos modulares, no como campos primos.
La ampliación a bases pares es de este experimento: no se han añadido al selector del atlas.

## Inventario de resultados

Los octantes contados aquí son abiertos; el JSON conserva sus poblaciones y los puntos sobre planos.

| Base | Estados | No negativo | Centrado, empate + | Centrado, empate − | Fijos de −s |
|---|---:|---:|---:|---:|---:|
| B2 | 8 | 1 | 1 | 1 | 8 |
| B4 | 64 | 1 | 8 | 8 | 8 |
| B6 | 216 | 1 | 8 | 8 | 8 |
| B8 | 512 | 1 | 8 | 8 | 8 |
| B10 | 1000 | 1 | 8 | 8 | 8 |
| B12 | 1728 | 1 | 8 | 8 | 8 |
| B14 | 2744 | 1 | 8 | 8 | 8 |
| B3 | 27 | 1 | 8 | 8 | 1 |
| B5 | 125 | 1 | 8 | 8 | 1 |
| B7 | 343 | 1 | 8 | 8 | 1 |
| B11 | 1331 | 1 | 8 | 8 | 1 |
| B13 | 2197 | 1 | 8 | 8 | 1 |
| B17 | 4913 | 1 | 8 | 8 | 1 |

## Resultado e interpretación

**La hipótesis no se sostiene con representantes centrados:** las seis bases pares B4, B6, B8, B10, B12 y B14 ocupan los ocho octantes.
Con representantes no negativos, todas las bases —incluidos los seis primos impares de control— quedan en el sector no negativo.
Por tanto, esa restricción es de la representación en este ensayo, no una propiedad exclusiva de paridad o primalidad.

**Contraejemplo explícito en B4:** (1,1,1) se levanta a (1,1,1), y (3,3,3) a (−1,−1,−1).
Tras normalizar y esferificar dan aproximadamente (0.288675,0.288675,0.288675) y su opuesto.
Ambos tienen radio 0.5: están en octantes opuestos, dentro de la bola.

**Lo que sí distingue las bases pares:** contienen el residuo no nulo n/2 fijo bajo negación.
En dimensión tres existen ocho puntos fijos, pues cada coordenada puede ser 0 o n/2.
En bases impares solo el origen es fijo. El cociente por negación tiene (n³+8)/2 órbitas para las pares,
y (n³+1)/2 para las impares. Estas son órbitas algebraicas, NO clases medidas por las cámaras.

B2 es el extremo: sus ocho estados son fijos. Cada elección uniforme de representantes por eje muestra un octante;
las orientaciones con signo permiten recorrer los ocho sin añadir estados algebraicos.

## Límites

- No se ejecutaron M_off ni las firmas de cámaras para las bases compuestas.
- No se midió ni definió el «género» de la teoría del usuario.
- No se deduce primalidad a partir de esta geometría: los controles impares aquí son primos, no todos los impares posibles.
- Los conteos son comprobaciones de la representación; no son evidencia física ni calibración A/B/C/D.
- No se modifica el atlas, el snapshot, la vista cúbica, B0/B1 ni los sellos.
- SHA-256 identifica los archivos de la corrida; no acredita autoría independiente ni cadena de custodia.

## Reproducción e inventario de evidencias

- Script: artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs
- Geometría compartida: artifacts/aetheria-preview/src/lib/spherical-geometry.ts
- Datos completos: INVENTARIO_BASES_PARES_ESFERICAS.json, junto a este anexo.
- Ejecutar: node artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs
- Verificar sin sobrescribir: node artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs --check
- SHA-256 geometría: 7db7a15d89ea1bc086b90b2102a5e61d7d1e6f50d795cfb8c5296c0d561b5134
- SHA-256 experimento: dd90dd2d83d0b7ae1dc5fdaf4de063df9b189604822a4eb0f0e9f08077a2151f
