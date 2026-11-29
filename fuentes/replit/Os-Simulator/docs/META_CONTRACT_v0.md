# AETH3R META-CONTRACT v0 — Capa axiomática

**Pre-especificación fundacional.**  
Capa axiomática de la cual desciende `docs/metakernel_spec.md` v8.0.

> Este documento NO es spec de implementación. Define los principios que cualquier versión del metakernel debe respetar para llamarse AETH3R. La spec v8.0 es **una** instanciación concreta del meta-contrato; futuras versiones (v9.0, v10.0) deben mantener coherencia con este v0.
>
> **Distinción clave** vs `docs/AETH3R_META_CONTRACT_v0.md`:
> - **Este doc** (`META_CONTRACT_v0.md`) = **10 cláusulas axiomáticas** filosóficas. Capa más alta. No se modifica para ajustar al código.
> - **El otro** (`AETH3R_META_CONTRACT_v0.md`) = **puente operativo** entre el corpus legacy SistemaGPT y la arquitectura viva. 4 capas concretas, mapeo legacy. Se actualiza con la realidad del código.

---

## 0. Principio de compresión

Todo sistema suficientemente complejo debe poder expresarse mediante una estructura mínima reproducible.

> La complejidad no se preserva acumulando memoria infinita.  
> Se preserva manteniendo **relaciones invariantes**.

---

## 1. El 0 Cifral

El `0` no representa ausencia. El `0` representa:

- espacio potencial,
- capacidad estructural,
- contexto de manifestación,
- generador de base.

```
0 = vacío
0 = espacio de posibilidad
```

Toda base emerge desde un espacio cifral previo.

---

## 2. El Tick

Un tick **no es una unidad temporal fija**. Un tick es:

> una transición observable de estado.

Puede representar: tiempo, intercambio, resonancia, salud, coordinación, bifurcación, sincronización.

---

## 3. Valor

El valor no es solamente monetario:

```
valor = energía + tiempo + riesgo + salud + utilidad
```

Toda divisa válida debe poder relacionarse con al menos una dimensión física o vital.  
*(Esta es la forma fuerte del Principio de Suma 0 que rige `metakernel_spec.md` v8.0.)*

---

## 4. Divisas

### Externas
`EUR, USD, BTC, ETH, ...` — representan consenso económico externo.

### Internas
`AIR, PULSE, GLOW, KLEIN, ROOT, LINK` — representan estados funcionales del sistema.

---

## 5. Determinismo y Caos

Todo sistema operativo necesita:

- una región **determinista** (reproducibilidad),
- una región **probabilística** (adaptación).

> La inteligencia surge en la regulación entre ambos.

---

## 6. Observador

Un observador no es solamente quien mira. Un observador:

- interpreta,
- selecciona,
- prioriza,
- modifica el sistema mediante relación.

Todo sistema suficientemente complejo termina generando observadores internos.

---

## 7. Soberanía

La soberanía computacional implica:

- comprensión,
- auditabilidad,
- capacidad de reproducción,
- capacidad de separación.

> Un sistema que no puede ser comprendido por sus participantes genera dependencia opaca.

---

## 8. Núcleo irreductible

El núcleo irreductible es el conjunto mínimo de estructuras necesarias para reconstruir el sistema. Actualmente:

1. Radikal Algebra
2. Radikal State
3. NodePacket
4. QuantumMarket
5. Auth fail-closed
6. Unified Tick Contract

---

## 9. Compresión ontológica

La compresión NO consiste en borrar información. Consiste en:

- preservar relaciones fundamentales,
- minimizando coste estructural.

---

## 10. Principio final

> La estructura debe sobrevivir incluso cuando la memoria falle.  
> Porque una memoria infinita es imposible.  
> Pero una **relación reproducible** puede reconstruirse.

---

## Apéndice — Trazabilidad meta-contrato → v8.0

| Cláusula meta-contrato | Implementación en v8.0 |
|------------------------|------------------------|
| §0 Compresión | `docs/COMPRESSION_AUDIT.md` (Fase A inventario forense) |
| §1 0 Cifral | `aeth3r_core/radikal_algebra.py` (A_∅) |
| §2 Tick = transición observable | `docs/UNIFIED_TICK_SPEC.md` (TickResult con `phase_before`/`phase_after` + `measurement`) |
| §3 Valor multidimensional | `metakernel_spec.md` §2 (Física-Economía-Salud) + Principio de Suma 0 |
| §4 Divisas externas/internas | `metakernel_spec.md` §3 + `aeth3r_core/fractal_wallet.py` + `aeth3r_core/L7_state/forex_table.py` |
| §5 Determinismo/Caos | `TickSource.deterministic` flag (UNIFIED_TICK_SPEC §3) + `VortexPhase {ORDEN, TRANSICION, CAOS}` |
| §6 Observador | `TickSource.is_observer` flag (UNIFIED_TICK_SPEC §3). Hoy ningún tick califica como observador puro (ver `kronos GET muta`). |
| §7 Soberanía | `metakernel_spec.md` §6 (QuantumMarket L4 = soberanía material) + §8 (auth fail-closed) |
| §8 Núcleo irreductible | `metakernel_spec.md` §1 — **discrepancia declarada**: v8.0 lista 5 archivos. El sexto (Unified Tick Contract) es spec C0 sin código aún. Entrará al núcleo en C1 cuando exista `aeth3r_core/tick/protocol.py`. |
| §9 Compresión ontológica | Sesión 2026-05-06 completa: Fase A (audit) + Fase B (rename/dedupe) + Fase C0 (UnifiedTick spec) + v8.0 (metakernel spec) |
| §10 Reproducibilidad | `tests/test_compression_invariants.py` (regresiones que bloquean reintroducción de duplicados/ciclos) |

---

**Document Version**: v0  
**Status**: Fundacional, no versionable hacia atrás  
**Posición jerárquica**: Por encima de toda spec de implementación  
**Próxima revisión**: solo si se descubre una invariante faltante. NO se modifica para ajustar a la implementación; al revés.
