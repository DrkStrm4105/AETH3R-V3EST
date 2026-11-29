# Suplemento — distinguir primalidad de paridad

## Protocolo y alcance

Ensayo local exhaustivo, determinista y reproducible. El protocolo
[PROTOCOLO_PRIMALIDAD_PARIDAD.md](PROTOCOLO_PRIMALIDAD_PARIDAD.md) se fijó antes
de ejecutar; no es un prerregistro externo ni una evaluación independiente.
Replit Agent conoce el corpus. No hay sello nuevo ni promoción.
El [anexo anterior](ANEXO_BASES_PARES_ESFERICAS.md) y su inventario se conservan
sin cambios como traza; sus trece bases se recalculan y comparan campo a campo.

Se usa (Z/nZ)³ y la geometría real compartida del atlas, sin modificarlo.
No negativo: a/(n−1). Centrado: a si a≤⌊n/2⌋, a−n en caso contrario,
dividido por ⌊n/2⌋; en pares se prueba también −n/2 en vez de +n/2.
Ambas convenciones centradas coinciden para los impares.
La transformación f(u)=u‖u‖∞/‖u‖₂, f(0)=0, preserva signos, no volumen.
Se trata de una bola con interior, no solo de su superficie.
Octantes abiertos: signos estrictos; planos separados. Tolerancia geométrica
10⁻¹²; posiciones identificadas a diez decimales; inversa, radios y signos comprobados.

## Inventario geométrico y algebraico

Octantes en orden: no negativo / centrado empate + / centrado empate −.
Los conteos de planos, fijos y órbitas son iguales en las tres convenciones.
El JSON contiene poblaciones por octante (incluidos ceros), estados fijos,
frontera y número de estados cuya negación es el opuesto geométrico.
Las órbitas se enumeran por visita de s y −s, y luego se comprueba la fórmula.

| Base | Grupo | Estados | Octantes NN/C+/C− | En planos | Fijos / órbitas de 1 | Órbitas de 2 | Órbitas totales |
|---|---|---:|---:|---:|---:|---:|---:|
| B2 | par | 8 | 1/1/1 | 7 | 8 | 0 | 8 |
| B4 | par | 64 | 1/8/8 | 37 | 8 | 28 | 36 |
| B6 | par | 216 | 1/8/8 | 91 | 8 | 104 | 112 |
| B8 | par | 512 | 1/8/8 | 169 | 8 | 252 | 260 |
| B10 | par | 1000 | 1/8/8 | 271 | 8 | 496 | 504 |
| B12 | par | 1728 | 1/8/8 | 397 | 8 | 860 | 868 |
| B14 | par | 2744 | 1/8/8 | 547 | 8 | 1368 | 1376 |
| B3 | primo impar | 27 | 1/8/8 | 19 | 1 | 13 | 14 |
| B5 | primo impar | 125 | 1/8/8 | 61 | 1 | 62 | 63 |
| B7 | primo impar | 343 | 1/8/8 | 127 | 1 | 171 | 172 |
| B11 | primo impar | 1331 | 1/8/8 | 331 | 1 | 665 | 666 |
| B13 | primo impar | 2197 | 1/8/8 | 469 | 1 | 1098 | 1099 |
| B17 | primo impar | 4913 | 1/8/8 | 817 | 1 | 2456 | 2457 |
| B9 | compuesto impar | 729 | 1/8/8 | 217 | 1 | 364 | 365 |
| B15 | compuesto impar | 3375 | 1/8/8 | 631 | 1 | 1687 | 1688 |
| B21 | compuesto impar | 9261 | 1/8/8 | 1261 | 1 | 4630 | 4631 |
| B25 | compuesto impar | 15625 | 1/8/8 | 1801 | 1 | 7812 | 7813 |
| B27 | compuesto impar | 19683 | 1/8/8 | 2107 | 1 | 9841 | 9842 |
| B33 | compuesto impar | 35937 | 1/8/8 | 3169 | 1 | 17968 | 17969 |

### Poblaciones de los controles compuestos

En no negativo hay (n−1)³ puntos en +++ y ninguno en otros octantes abiertos.
En cada convención centrada impar, cada uno de los ocho octantes tiene
((n−1)/2)³ puntos. En planos hay n³−(n−1)³ puntos, contados una sola vez.

| Base | +++ no negativo | Cada octante centrado | En planos | Estados antipodales NN/C+/C− |
|---|---:|---:|---:|---:|
| B9 | 512 | 64 | 217 | 1/729/729 |
| B15 | 2744 | 343 | 631 | 1/3375/3375 |
| B21 | 8000 | 1000 | 1261 | 1/9261/9261 |
| B25 | 13824 | 1728 | 1801 | 1/15625/15625 |
| B27 | 17576 | 2197 | 2107 | 1/19683/19683 |
| B33 | 32768 | 4096 | 3169 | 1/35937/35937 |

«Antipodal» aquí significa f(lift(−s))=−f(lift(s)), no equivalencia por cámaras.
El origen satisface esa igualdad, pero es una órbita de uno, no una pareja.
Con no negativos solo el origen cumple la igualdad. En pares centrados la
cumplen (n−1)³ estados: los que no tienen ninguna coordenada n/2.
Los dos representantes de ese residuo son el mismo estado modular; no se duplican.

## Contraste de las hipótesis fijadas

- **H_exclusividad: falsada.**
  Contraejemplos compuestos: B9, B15, B21, B25, B27, B33.
  Todos tienen ocho octantes centrados, un solo fijo, parejas para todos los
  estados restantes y negación geométricamente antipodal bajo ambas convenciones
  centradas. Esas observaciones no separan primalidad de imparidad.
- **H_paridad_representación: no falsada en las 19 bases ejecutadas.**
  Discrepancias: 0. No negativo restringe todas las bases
  a +++ más planos. Centrado ocupa ocho octantes salvo B2. Un fijo frente a
  ocho distingue impar/par, no primo/compuesto: B2 es primo y tiene ocho fijos.
- **H_raices_exclusivas: falsada.**
  B9, B25, B27 también tienen exactamente
  las raíces ±1 de x²=1. Esta lectura multiplicativa no es la negación aditiva.

**Contraejemplo explícito B9:** los estados (1,1,1) y (8,8,8) tienen
representantes centrados (1,1,1) y (−1,−1,−1); al dividir por 4 y esferificar
dan ±(0.144337567, 0.144337567, 0.144337567), radio 1/4.
B9 es compuesto y presenta esa pareja de signos opuestos.

## Qué sí distingue la aritmética multiplicativa

Se buscan inversos y testigos de producto cero directamente entre los residuos.
El JSON conserva todos los inversos y un testigo no nulo por divisor de cero.

| Base | Raíces de x²=1 | Unidades | Divisores de cero no nulos | Ejemplo de producto cero |
|---|---|---:|---:|---|
| B2 | 1 | 1 | 0 | ninguno |
| B4 | 1, 3 | 2 | 1 | 2·2 ≡ 0 (mod 4) |
| B6 | 1, 5 | 2 | 3 | 2·3 ≡ 0 (mod 6) |
| B8 | 1, 3, 5, 7 | 4 | 3 | 2·4 ≡ 0 (mod 8) |
| B10 | 1, 9 | 4 | 5 | 2·5 ≡ 0 (mod 10) |
| B12 | 1, 5, 7, 11 | 4 | 7 | 2·6 ≡ 0 (mod 12) |
| B14 | 1, 13 | 6 | 7 | 2·7 ≡ 0 (mod 14) |
| B3 | 1, 2 | 2 | 0 | ninguno |
| B5 | 1, 4 | 4 | 0 | ninguno |
| B7 | 1, 6 | 6 | 0 | ninguno |
| B11 | 1, 10 | 10 | 0 | ninguno |
| B13 | 1, 12 | 12 | 0 | ninguno |
| B17 | 1, 16 | 16 | 0 | ninguno |
| B9 | 1, 8 | 6 | 2 | 3·3 ≡ 0 (mod 9) |
| B15 | 1, 4, 11, 14 | 8 | 6 | 3·5 ≡ 0 (mod 15) |
| B21 | 1, 8, 13, 20 | 12 | 8 | 3·7 ≡ 0 (mod 21) |
| B25 | 1, 24 | 20 | 4 | 5·5 ≡ 0 (mod 25) |
| B27 | 1, 26 | 18 | 8 | 3·9 ≡ 0 (mod 27) |
| B33 | 1, 10, 23, 32 | 20 | 12 | 3·11 ≡ 0 (mod 33) |

Los primos tienen todos sus residuos no nulos invertibles y ningún divisor de
cero no nulo. Cada compuesto ensayado tiene divisores de cero y no todos sus
residuos no nulos son invertibles. Esto sí separa primalidad de composición
en Z/nZ, no los octantes ni los pares aditivos. Las raíces adicionales de 1
en B15, B21 y B33 distinguen esos casos, pero su ausencia no certifica primalidad.
En B2, +1 y −1 son el mismo residuo.

### Justificación algebraica, distinta del alcance de la corrida

La negación es una involución para todo módulo n: −(−s)=s.
Sus fijos resuelven 2s=0; hay gcd(2,n) soluciones por coordenada y
gcd(2,n)³ en dimensión tres. Todo lo demás se agrupa en órbitas de dos, dando
(n³+gcd(2,n)³)/2 órbitas. Ningún paso requiere que n sea primo.
En impares, el levantamiento centrado cumple c(−a)=−c(a) y f es impar,
lo que explica la simetría observada.

Para un primo p, todo residuo no nulo tiene inverso por Bézout. Si n=ab
con 1<a,b<n, a y b son divisores de cero: ab≡0. Es la distinción campo/anillo.
Para p primo impar, (x−1)(x+1)=0 en el campo implica x=±1.
Para p^k impar, gcd(x−1,x+1) divide 2, de modo que p^k debe dividir
completamente uno de los factores: también hay solo dos raíces.
Para el producto de dos primos impares distintos, el teorema chino del resto
permite dos signos independientes y da cuatro raíces.
Esto explica, sin generalizar por mera muestra, por qué B9/B25/B27 y
B15/B21/B33 difieren multiplicativamente pero no en la negación aditiva.

## Límites

- «±1» se ha operacionalizado en las lecturas anteriores; no se pretende
  refutar toda posible interpretación de la idea del usuario.
- Las bases compuestas son anillos Z/nZ; no se usan campos F9, F25 o F27,
  cuyas operaciones son diferentes pese a compartir cardinalidad.
- No se ejecutaron M_off ni firmas de cámaras; estas órbitas NO son clases
  medidas por cámaras. La coincidencia de una fórmula no establece equivalencia.
- No se interpreta «género» sin definición operacional. No hay inferencia
  física, calibración A/B/C/D, independencia acreditada ni sincronización
  acreditada con un corpus externo.
- Atlas visible, snapshot, sellos, umbrales, B0 y B1 permanecen intactos.
- Los hashes identifican contenidos, no certifican autoría ni fecha de prerregistro.

## Reproducción

Requiere Node y TypeScript ya disponibles en el workspace.
Desde la raíz:

```sh
node artifacts/aetheria-preview/scripts/inventario-primalidad-paridad.mjs
node artifacts/aetheria-preview/scripts/inventario-primalidad-paridad.mjs --check
node artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs --check
```

El primer comando genera solo este suplemento y su JSON. --check recalcula y
compara ambos exactamente sin escribir; se puede invocar también mediante ruta
absoluta desde otro directorio. Una discrepancia termina con error explícito.
Datos: [INVENTARIO_PRIMALIDAD_PARIDAD.json](INVENTARIO_PRIMALIDAD_PARIDAD.json).

### SHA-256 de las entradas

- lab_aetheria/archivos_lab/PROTOCOLO_PRIMALIDAD_PARIDAD.md: `a4b3ff10bbf424158db2e34b5f3839686ac0d54019fad8b1267fa5e7c7453bf6`
- artifacts/aetheria-preview/scripts/inventario-primalidad-paridad.mjs: `2e331f98d6f8246365e631e1f64de286e2a38b4c7e57f6426f118c5727235398`
- artifacts/aetheria-preview/src/lib/spherical-geometry.ts: `7db7a15d89ea1bc086b90b2102a5e61d7d1e6f50d795cfb8c5296c0d561b5134`
- artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs: `dd90dd2d83d0b7ae1dc5fdaf4de063df9b189604822a4eb0f0e9f08077a2151f`
- lab_aetheria/archivos_lab/INVENTARIO_BASES_PARES_ESFERICAS.json: `f158d0d3213b7f169518c21a2d2923cfe22b792a242e39a515548f8db6e4aa42`
- lab_aetheria/archivos_lab/ANEXO_BASES_PARES_ESFERICAS.md: `416505290d2892161fd39922a11a5240b24ee10424185c8b7725b3846313de96`
