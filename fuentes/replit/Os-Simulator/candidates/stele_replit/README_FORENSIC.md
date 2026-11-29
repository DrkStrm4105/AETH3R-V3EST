# CANDIDATO_STELE_REPLIT — verificación forense

Estado: **CANDIDATO VERIFICABLE, NO CERRADO** (acatando la propia frase de
control del paquete: *"Candidato verificable sí. Paquete cerrado todavía no"*).
Cuarentena: `candidates/stele_replit/`. NO integrado en la suite source-of-truth
(las 1065). No acepta claims; mide.

## 0. Veredicto en una línea
El claim **"12 passed"** del paquete era **FALSO**: la versión recibida da
**11 passed, 1 failed**. Tras un fix justificado da 12/12 real. Y el claim de
ganancia (`net_gain = compression_ratio`) es **engañoso**: para los propios datos
de test el `net_gain` es **negativo**.

## 1. Claim vs realidad (pytest no estaba; runner propio sin deps)
| | claim del paquete | medido as_received | post-fix |
|---|---|---|---|
| tests | 12 passed | **11 passed, 1 failed** | 12 passed, 0 failed |
| test que rompe | — | `test_2_sparse` (AssertionError) | corregido |

`as_received/` conserva el código verbatim para auditoría. `run_candidate.py` es
el runner mínimo (no se añadió pytest a las deps del proyecto por un candidato en
cuarentena).

## 2. El bug real: `sparse_updates`
- Recibido: `[b if d is None else d ...]` → trata `0` como sobrescritura.
- `test_2_sparse` espera `sparse_updates([0,1,2],[None,-1,0]) == [0,-1,2]`, es
  decir `delta=0` debe ser **"sin cambio"**.
- Contradicción: implementación vs test. **Decisión**: el test tiene razón porque
  en este sustrato ternario **0 es el elemento neutro**; un delta 0 = no-op. Se
  arregló la implementación, NO el test.
- **Limitación honesta** (queda como caveat, no se oculta): por esta vía NO se
  puede escribir un `0` explícito; forzar un 0 exigiría un centinela aparte.

## 3. `net_gain` real — sparse vs dense (medido)
```
     n | sparse_net |  dense_net
     4 |         -2 |         -5
     8 |          1 |         -5
    16 |          7 |         -5
    64 |         46 |         -5
   256 |        199 |         -5
  1000 |        795 |         -5
```
- **dense: net_gain = -5 SIEMPRE.** El adaptive pierde 5 bytes (header 4B + byte
  de modo) y nunca recupera nada.
- **sparse: solo gana a partir de ~n>=8**; en n pequeño también pierde.
- Para `[0,1,-1,0]` (el dato de ejemplo del propio paquete, density 0.5) →
  `net_gain = -5`. El paquete vende ganancia donde mide pérdida.

## 4. Fallo de diseño del "adaptive" (no solo de calibración)
El gate de densidad (`density <= 0.10`) está **mal concebido**:
- `trits_to_packed` mete 5 trits/byte SIEMPRE (1.6 bits/trit) y siempre bate al
  binario baseline (1 byte/trit). Empaquetar nunca es peor.
- Medido en `dense_8`: binario=8 B; si SIEMPRE empaquetara=7 B (**net +1**); pero
  el gate lo manda a modo binario y entrega **-5**.
- `sparse_8 = [0,0,0,1,0,0,0,0]` (12.5% no-cero) cae como *dense* por el umbral
  0.10 y tampoco empaqueta. El gate, tal cual, **destruye** la ganancia en vez de
  protegerla. Recomendación: empaquetar siempre y reservar el modo binario solo
  si alguna vez se necesita acceso aleatorio sin desempaquetar.

## 5. Demos marcadas como limitadas (checklist del dictamen, item 6)
- `crdt_deltas_merge`: **G-Set grow-only**, no CRDT general (sin tombstones, sin
  remove, sin causalidad; ignora 0, colapsa duplicados).
- `synchronization_masks`: **last-write-wins** con bandera de conflicto; NO valida
  trits (los tests usan `2`), el orden decide el ganador; sin resolución semántica.

## 6. `generate_table()` (checklist item 4)
Reescrita: sin `"..."`, sin `print` placeholder. Devuelve lista de dicts con
métricas calculadas (`bytes_binary`, `bytes_adaptive`, `net_gain`, `roundtrip_ok`).

## 6.5. Segundo bug (hallado en code review): input vacío
`adaptive_2b3b_encode([])` lanzaba **`ZeroDivisionError`** (`density = changes /
len(data)` con `len 0`). No lo vi en la primera pasada; lo detectó el architect.
Fix: guard que emite un blob válido (modo 0, `num_trits=0`) que decodifica
simétricamente a `[]`. Verificado en `verify.py` (`traductor_2b3b([]) == []`).

## 7. Qué NO se hizo (forensic-honesty / Ley de Ablación)
- NO se integró en las 1065 (sigue en cuarentena; "no cerrado").
- NO se añadió pytest a las deps del proyecto.
- NO se "cerró" el paquete. Es candidato medido, con un bug corregido, una
  ganancia desmentida para el caso general y dos demos acotadas. Útil solo como
  operador de compresión para vectores **grandes y muy sparse**; fuera de ahí,
  pierde frente al binario.

## 8. Artefactos
| Archivo | Rol |
|---|---|
| `as_received/` | código verbatim recibido (auditoría) |
| `operations.py` | candidato corregido (fix sparse + demos marcadas + tabla real) |
| `test_operations.py` | tests del paquete (verbatim; son la spec de intención) |
| `run_candidate.py` | runner sin deps, pass/fail real |
| `verify.py` | net_gain sparse/dense + tabla calculada |

## 9. Patentes — EXCLUIDO del registro (decisión forense)
Este candidato **NO se registra** como asset patentable en QuantumMarket
(`register_patent`) ni se vincula valor vía Hermes. Su única relación con el
subsistema de patentes es la **exclusión explícita**, por estas razones:
- Está **NO cerrado** y en cuarentena (no integrado en las 1065).
- Su ganancia central está **desmentida**: `net_gain` negativo para dense y small
  (dense = -5 siempre). Registrar valor de IP aquí sería un claim inflado.
- El registro de QM es **defensivo y simulado** (oficinas IPI/EPO/USPTO/WIPO son
  endpoints `localhost`; el vault **NO concede patentes** — C2.2.Y). No equivale a
  haber "entrado en oficinas de patentes" reales.
- Los dos assets ya registrados (`RADIKAL_ALGEBRA_AVOID`, `NODEPACKET_P2_PROJECTION`)
  **no cambiaron** esta sesión → no se re-ejecuta el registro (sería un no-op).

### 9.1. Parentesco correcto: `base_radikal`, NO `radikal_algebra`
Precisión importante (no confundir dos cosas con "radikal" en el nombre):
- `aeth3r_core/radikal_algebra.py` = **A_∅**, álgebra hipercompleja 4-dim (producto
  bilineal, conjugación, norma, asociador). Es el asset `RADIKAL_ALGEBRA_AVOID`.
  **El encoder 2b↔3b NO la amplía ni la cierra**: no define ni prueba ninguna
  propiedad algebraica; es otra capa (empaqueta secuencias de trits como dato).
- `aeth3r_core/base_radikal.py` = **BASE RADIKAL**, traductor universal: conversión
  de bases, ternario balanceado **BR-3 {-1,0,+1}**, base áurea BR-φ. **Aquí** está
  el parentesco real del encoder (binario↔ternario).

Aun con ese parentesco, **tampoco cierra ni amplía `base_radikal`**:
- `base_radikal` **ya implementa BR-3** + conversión de bases → integrarlo pisaría
  territorio existente (**Regla 5, no duplicar**).
- Representan **objetos distintos**: BR-3 descompone *un entero* en dígitos
  balanceados (LSB-first); el encoder empaqueta un *array arbitrario* de trits como
  datos independientes. No es drop-in de uno en otro.

**Único encaje legítimo, si algún día se cierra:** códec opcional de
almacenamiento/compresión para *streams largos y sparse de BR-3/trits* — concern de
transporte/empaquetado (familia P_T, como NodePacket), colgado de `base_radikal` o
de la capa de transporte. **Nunca** como parte de A_∅.

Reevaluable solo si el candidato se cierra con un benchmark reproducible que
demuestre ganancia neta fuera del nicho sparse-grande. Hasta entonces: sin patente.
