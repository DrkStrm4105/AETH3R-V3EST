# EXTERNAL_DOCS_RECONCILED — reconciliación forense de documentos externos

> **ID:** EXT-RECON-001
> **Naturaleza:** REFERENCIA read-only. NO es spec, NO es roadmap, NO concede valor.
> Cataloga artefactos que llegaron **de fuera** del repo (adjuntos, briefs, papers,
> reportes de laboratorio LLM) y
> mapea cada claim contra la realidad del filesystem.
> **Sello:** `forensic-honesty`. No importa ningún claim externo como verdad del repo;
> marca cada cosa como real / inflada / narrativa / distinto-linaje / sin-relación.
> **Última generación:** 2026-06-19.
> **Regla #0:** este doc no añade código; nada aquí es criptográficamente seguro ni una
> aprobación de valor (anti-Goodhart).

## Por qué existe

Llegaron 4 documentos externos pidiendo "reconciliarlos/integrarlos" (y, después, un
5º tipo: reportes de laboratorio LLM — §5). Integrarlos literalmente violaría
forensic-honesty: contienen métricas falsas respecto al repo, un formalismo que NO está
implementado, un linaje de arquitectura ya superado, y un artefacto sin relación. Este doc es la cuarentena auditable: una sola fuente para
saber qué entró de fuera y qué de eso es real, sin contaminar specs ni `replit.md`.

Complementa (no duplica) a `AETH3R_v7.2_RECONCILED.md` (filtro real-vs-marketing del
linaje v7.2 **interno**) y `MAPA_REAL_REPO.md` (inventario del repo). Este se ocupa
solo de lo **externo**.

**Adición 2026-06-19:** se sumó una serie de reportes de "laboratorio hostil" (LLM
"Gr0k") sobre un operador hipotético "adaptive reversible 2b↔3b". Misma cuarentena:
sin código en el repo, métricas autorreportadas no reproducidas (§5).

## Tabla resumen

| Artefacto (en `attached_assets/`) | Qué afirma | Realidad del repo | Veredicto |
|---|---|---|---|
| `INVESTOR_BRIEF_*.pdf` (x2, duplicado) | 76 tests, ~18,000 líneas, valuación DCF $X M, "theorems proven", N patentables | Suite real **1065 tests** (1 skipped) vía workflow `suite_completa`; valuaciones sin DCF auditado en repo | **INFLADO / marketing externo.** NO es spec. Métricas NO citables como estado del repo. |
| `paper_b2r_*.pdf` | b2R = sistema de **4 estados** {00,01,11,10}: grupo de Klein V₄, código Gray, magma polar, lectura vectorial R², patrón 3-4-7, bijeción RCABR3 (19×27 ≡ 1 mod 512) | `aeth3r_core/base_radikal.py` implementa **ternario balanceado BR-3** {-1,0,1} + **base áurea BR-φ** + Shamir. Es OTRA construcción. | **DISTINTO + SIN CÓDIGO.** Núcleo matemático rescatable, envoltorio narrativo. NO conflar con BR-3. |
| `AETHER_CORE_v5.0_Architecture_*.docx` | 7 niveles, rejilla holográfica 512×512, CVO ternario, lenguaje privado, Protocolo Lazarus, 512MB | Linaje v5.0 **anterior**, superado por la reconciliación v7.2→v8.0 | **DISTINTO-LINAJE / narrativo.** Ver `AETH3R_v7.2_RECONCILED.md` + `metakernel_spec.md` (v8.0). |
| `query_*.rdf` | Service description SPARQL/GeoSPARQL genérico | No hay SPARQL, triplestore ni GeoSPARQL en el repo | **SIN RELACIÓN.** Probable artefacto de exportación. No se integra. |
| `Pasted-Laboratorio-hostil-*.txt` | ~13 paquetes "Gr0k" sobre operador **adaptive 2b↔3b**: conversion_cost, header/sparse, semantic_loss, rollback, CRDT deltas/causality/G-Set, vector_clocks (rechazado), sync masks, +detalle de las 8 ops y algoritmo del traductor; métricas 0.0009–0.0015 ms, net_gain>0, roundtrip/recovery=1.0 | **SIN CÓDIGO** del operador; único traductor real `base_radikal.py` (BR-3/BR-φ, otro linaje); métricas sin benchmark/test que las reproduzca | **NARRATIVO-DISCIPLINADO / autorreportado.** El propio lab dice "a STELE/Replit: nada". Cuarentena §5. |

## Detalle por documento

### 1. INVESTOR_BRIEF (`INVESTOR_BRIEF_*.pdf`, dos copias idénticas)

Documento de presentación a inversores. Forensic-honesty:

- **Métricas de ingeniería falsas vs repo.** El brief habla de ~76 tests y ~18,000
  líneas. El estado real verificable es **1065 tests OK, 1 skipped** (workflow
  `suite_completa`, envuelto en `bash -lc` por `LD_LIBRARY_PATH` — ver gotcha numpy).
  Cualquier conteo del brief NO describe este repo.
- **Valuaciones = marketing.** No existe modelo DCF ni baseline económico auditado en
  el repo (`economic_baseline.json` es criterio de cierre **futuro** de C2, aún no
  generado). Las cifras monetarias son aspiracionales, no derivables del código.
- **"Theorems proven".** Si se refieren a propiedades del paper b2R (estructura de
  grupo V₄, magma polar), son matemática del paper, NO teoremas sobre el código del
  repo, y el b2R de 4 estados **no está implementado** (ver §2).
- **Veredicto:** artefacto externo de inversión. NO es spec, NO entra en `SPEC_INDEX`
  como contrato. Citarlo como estado técnico del repo sería falso.

### 2. paper b2R (`paper_b2r_*.pdf`) — NO conflar con BR-3

El paper formaliza un sistema **b2R de 4 estados** sobre pares de bits
{00, 01, 11, 10}: estructura de grupo de Klein V₄, ordenación tipo código Gray, una
operación de magma polar, una lectura vectorial en R², un patrón 3-4-7 y una bijeción
"RCABR3" apoyada en 19×27 ≡ 1 (mod 512).

**Esto NO es lo que hay en el repo.** `aeth3r_core/base_radikal.py` ("BASE RADIKAL")
es **ternario balanceado BR-3** con cifras {-1, 0, 1} (Knuth) y **base áurea BR-φ**
(Bergman 1957), con reconstrucción exacta sobre Z[φ] y fragmentación Shamir (1979).
Tres símbolos balanceados ≠ cuatro estados binarios desdoblados. Son construcciones
distintas que comparten estética ("desdoblar", "sombra"), no álgebra.

- **Núcleo rescatable:** la estructura V₄ y el código Gray son matemática válida y
  podrían formalizarse algún día como spec propia si hubiera código.
- **Estado:** **SIN CÓDIGO.** El b2R de 4 estados no existe en el repo.
- **Gotcha (registrar):** NO conflar `b2R` (4 estados, paper) con `BR-3` (ternario
  balanceado, `base_radikal.py`). Stance previa en
  `.agents/memory/encoding-stance.md`.

### 3. ÆTH3R_CORE v5.0 (`AETHER_CORE_v5.0_Architecture_*.docx`) — linaje superado

Describe una arquitectura v5.0: 7 niveles, rejilla holográfica 512×512, CVO ternario,
un "lenguaje privado", "Protocolo Lazarus" y un presupuesto de 512MB. Es un **linaje
anterior** al que vive en el repo. La reconciliación interna v7.2 ya separó lo sólido
de lo poético (`AETH3R_v7.2_RECONCILED.md`), y la source-of-truth operativa es la v8.0
(`metakernel_spec.md`). El contenido v5.0 es mayormente **narrativo/aspiracional** y
está superado; se conserva como contexto histórico, no como arquitectura vigente.

- **Veredicto:** distinto-linaje / narrativo. Cruzar con `AETH3R_v7.2_RECONCILED.md`,
  `metakernel_spec.md`, `AETHER_OS_TECHNICAL_REPORT.md`. No genera spec nueva.

### 4. query_*.rdf — sin relación

Es una *service description* RDF de un endpoint SPARQL/GeoSPARQL genérico. El repo no
tiene SPARQL, ni triplestore, ni funciones GeoSPARQL. Sin punto de anclaje. Probable
artefacto de exportación de otra herramienta. **No se integra.**

### 5. Laboratorio hostil — operador "adaptive reversible 2b↔3b" (`Pasted-Laboratorio-hostil-*.txt`)

Una serie de ~13 "paquetes" de análisis generados por un LLM ("Gr0k") bajo un marco de
"laboratorio hostil", todos sobre el mismo operador hipotético: un traductor **adaptive
reversible 2b↔3b** (binario↔ternario que conmuta de modo según densidad). Cada paquete
sigue una plantilla de 10 secciones (hipótesis mínima, baselines A/B/C, métricas, costes,
veredicto, "qué debería pasar a STELE/Replit").

Paquetes y veredictos **autorreportados** por el lab:

- `CONVERSION_COST` — aceptado (header +2 bytes; "0.0009 ms/tick"; net_gain>0 en sparse).
- `HEADER_OVERHEAD` / `SPARSE_COMPRESSION` — aceptado (header 5 bytes = 1 modo + 4 longitud).
- `SEMANTIC_LOSS` — aceptado (bajo con density ≤ 10 %).
- `ROLLBACK` — aceptado (recovery_rate=1.0).
- `CRDT_DELTAS` — aceptado ("0.0012 ms/merge"; delta = lista de -1/0/+1 con posición).
- `CAUSALITY_IN_CRDT` — limitado (last-write-wins; "0.0015 ms/merge").
- `VECTOR_CLOCKS_IN_CRDT` — **RECHAZADO por el propio lab** ("Regla absoluta: No cumplida";
  O(n_réplicas) viola el minimalismo del operador).
- `CAUSALITY_GSET_FINAL_STATES` — aceptado (G-Set: union idempotente, merge_conflict_rate=0).
- `SYNCHRONIZATION_MASKS` — aceptado ("0.0011 ms/sync").
- `BINARY_VS_ADAPTIVE_MASKS` — aceptado (adaptivas ganan **solo** en sparse).
- `RESUMEN_EN_TABLA` — 1 operador "vivo", el resto archivado/rechazado.
- `DETAIL_8_OPERATIONS` — cerrado (enumera las 8 ops "permitidas" como límite absoluto).
- `DETAIL_TRADUCTOR_2B3B` — cerrado (algoritmo concreto del traductor; roundtrip_ok=1.0).

**Las 8 operaciones canónicas** (enumeradas por el lab): (1) traductor 2b↔3b, (2) sparse
updates (`0 = unchanged`), (3) rollback, (4) CRDT deltas (G-Set), (5) synchronization masks,
(6) incremental computation, (7) conversion cost, (8) semantic loss. El lab las declara
"límite absoluto, no se expanden".

**Algoritmo autorreportado del traductor** (`DETAIL_TRADUCTOR_2B3B`): entrada = lista de
-1/0/+1; `density = cambios/total`; si `density ≤ 0.10` → modo ternario (5 trits/byte,
little-endian), si no → modo binario (1 trit/byte); header fijo = 1 byte modo + 4 bytes
longitud (5 bytes); decode lee header + longitud exacta; garantía de roundtrip exacto.
Es concreto y falsable, pero **sin código ni test en el repo** que lo verifique.

**Forensic-honesty:**

- **SIN CÓDIGO.** No existe módulo "adaptive 2b↔3b" en el repo: el grep de
  `conversion_cost`/`net_gain`/`roundtrip_ok`/`write_ratio`/`semantic_loss`/`recovery_rate`
  no devuelve operador. El único traductor real es `aeth3r_core/base_radikal.py` —otro
  linaje: BR-3 ternario balanceado + BR-φ, sin benchmark de conversión.
- **Números no reproducidos.** Las métricas (0.0009–0.0015 ms, net_gain>0,
  roundtrip/recovery=1.0, merge_conflict=0) son **autorreportadas por el LLM**, sin harness
  de benchmark ni test en el repo. NO citables como medidas del proyecto.
- **El lab dice explícitamente "a STELE/Replit: nada"** y "geometría emergente: prohibida".
  Documentar aquí = registrar la cuarentena, NO implementar.
- **Disciplina en prosa ≠ verificación en código.** El marco (hipótesis mínima, baselines,
  refutar expansiones como vector clocks) está bien alineado con el ethos anti-expansión del
  repo; pero eso no convierte los claims en verdad medida aquí.
- **Rechazos del lab coherentes con el repo.** El resumen archiva/rechaza RCA, Fórmula
  Madre/b2R/Proyecciones, K@m1nO Z3r0, Dojo 12+1, geometría emergente y meta-análisis —
  consistente con stances vigentes (b2R cuarentenado §2; KAMINO `spec_replicable`,
  `pendiente_de_materializacion`).
- **No conflar tres cosas distintas:** el "2b↔3b" comparte estética con el debate b2R/BR-3
  (§2) pero es un **tercer** artefacto —un codec adaptativo con benchmarks—, distinto del
  paper b2R (4 estados, álgebra) y del BR-3 real (ternario balanceado, `base_radikal.py`).
- **Veredicto:** NARRATIVO-DISCIPLINADO / SIN CÓDIGO / autorreportado. El núcleo de ideas
  (packing ternario en sparse, CRDT G-Set, sync masks) podría volverse spec propia **si**
  apareciera código + benchmark reproducible. `DETAIL_TRADUCTOR_2B3B` (2026-06-19) ya da un
  algoritmo concreto y falsable: es el candidato más maduro a spec+benchmark, pero sigue
  **sin materializarse**. Hasta entonces, cuarentena.

## Conectores reales (referencia cruzada)

La petición incluyó "los conectores importantes (Hermes, Datakai, SSB)". Estos SÍ son
código real y viven en `replit.md` › *Where things live*. Resumen honesto de estado:

- **Hermes** (`aeth3r_core/L4_swarm/hermes_agent.py`): arbitraje de divisas internas
  (AIR/PULSE/GLOW…) ↔ externas, **Ley de Klein** (derrame 23% en montos >100).
  **OPERACIONAL (simulado):** `_simulate_market_data`; intenta importar
  `real_market_data.py`. El workflow `hermes_unified` valida la vía única de
  creación de nodos 'recommendation' en `app.py`, no audita este módulo.
- **Datakai** (`aeth3r_core/datakai.py`): framework ético de filtrado semántico
  (ClavEskl4 + Meredith Masks), emite `ContratoEtico` y compensación en AIR.
  **OPERACIONAL** como motor de lógica.
- **SSB** (`aeth3r_core/L4_swarm/shadow_banking.py`): **Self-Shadow Banking** — bóveda
  oculta / "trading onírico" (taskbar frontend `SSB-HERMES`). **NARRATIVO / stub**
  (sin persistencia DB real).

## Punteros

- `AETH3R_v7.2_RECONCILED.md` — filtro real-vs-marketing del linaje **interno** v7.2.
- `MAPA_REAL_REPO.md` — inventario forense del repo.
- `BASE_RADIKAL.md` + `aeth3r_core/base_radikal.py` — BR-3 / BR-φ reales (≠ b2R paper).
- `metakernel_spec.md` — source-of-truth v8.0.
- `SPEC_INDEX.md` — catálogo canónico (esta REFERENCIA está catalogada como EXT-RECON-001).
