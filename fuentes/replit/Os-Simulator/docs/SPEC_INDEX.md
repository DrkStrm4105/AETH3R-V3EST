# SPEC_INDEX — catálogo canónico de especificaciones

> **Naturaleza:** índice read-only. NO es spec, NO es roadmap. No modifica ninguna
> spec existente; solo las cataloga.
> **Objetivo:** dejar de depender de la memoria de las conversaciones — un actor nuevo
> (humano o agente) encuentra aquí qué specs existen, su estado y dónde vive su código/tests.
> **Mantenimiento:** al crear/congelar/implementar una spec, añade o actualiza su fila.
> **Última generación:** 2026-06-19.

## Leyenda

**Estado spec** (qué dice el documento sobre sí mismo):
- **BORRADOR** — abierta, sujeta a decisiones pendientes.
- **CONGELADA** — spec cerrada, citable como contrato.
- **DIRECTIVA** — orden operativa, no es contrato falsable.
- **REFERENCIA** — inventario/tabla read-only; no se "congela" ni "implementa".

**Estado impl** (qué hay realmente en el repo, independiente de lo que diga la cabecera):
- **IMPLEMENTADA** — existe código real + tests que la falsan.
- **PARCIAL** — solo una parte materializada (resto borrador).
- **SIN CÓDIGO** — solo documentación.
- **PENDIENTE** — declarada materializable pero sin materializar.
- **N/A** — no aplica (filosofía, referencia o directiva: no se implementa como módulo).

> Las dos columnas se mantienen **separadas a propósito**: una spec puede estar CONGELADA
> como contrato y a la vez tener la cabecera desfasada respecto al código. Cuando "Estado
> spec" y "Estado impl" se contradicen, **la columna de implementación refleja la realidad
> del filesystem** (ver notas forenses). Eso NO reescribe la spec; solo la describe.
>
> "Última rev" usa la fecha declarada en la cabecera de cada doc. **n/d** = el doc no declara
> fecha (consultar historia git). Forensic-honesty: no se inventan fechas.

## Especificaciones con barcode (Φ)

| ID | Nombre / archivo | Estado spec | Estado impl | Código asociado | Tests | Última rev |
|---|---|---|---|---|---|---|
| — (C1.0) | `UNIFIED_TICK_SPEC.md` — UnifiedTick | CONGELADA (C1; C2.0–C2.2 cerrados; C2.3 borrador) | IMPLEMENTADA | `aeth3r_core/tick/*` | `tests/test_tick_*.py` (protocol, registry, validator, adapters, vault, forex, health, measurement…) | activo C1/C2 |
| C2.2-Φ-001 | `C2_2_SPEC.md` — paso C2.2 (measurement) | CONGELADA | IMPLEMENTADA *(cabecera dice "no iniciada" — **stale**, nota 1)* | `aeth3r_core/tick/measurement*.py`, `value_mapping.py`, `forex.py`, `health.py`, `vault.py` | `test_tick_measurement_*.py`, `test_tick_value_mapping.py`, `test_tick_forex.py`, `test_tick_health_vector.py`, `test_tick_vault.py` | 2026-05-08 |
| C2.3-Φ-001 | `C2_3_SPEC.md` — scheduler C2.3 | BORRADOR (bloqueada: 15 decisiones §11 + alcance §12) | SIN CÓDIGO | — | — | n/d |
| TEE-Φ-001 | `TRANSFORMATIVE_EVIDENCE_ECONOMY.md` | CONGELADA (fundacional) | N/A (filosofía; informa vault/forex/health) | — | — | n/d |
| VMON-Φ-001 | `VALUE_MONITOR_SPEC.md` — AETH3R Value Monitor | BORRADOR (bloqueada: 6 decisiones §8) | SIN CÓDIGO | — (lee de `tick/health.py`, `measurement.py`, `mn3m051n3.py`, `tests/`) | — | 2026-07-06 |
| G6GEM-Φ-001 | `G6GEM_ADAPTER_SPEC.md` — adaptador ingreso | CONGELADA | IMPLEMENTADA *(cabecera dice "código no implementado" — **stale**, nota 1)* | `aeth3r_core/ingress/g6gem_adapter.py` | `tests/test_g6gem_adapter.py` (F1–F9) | n/d |
| G6GEM-02-Φ-001 | `G6GEM_02_BUS_HARDENING_SPEC.md` — hardening `event_bus.emit()` | CONGELADA (borrador→congelar) | IMPLEMENTADA | `server/event_bus.py` | `tests/test_event_bus_forensic.py` (FB1–FB4) | n/d |
| G6GEM-KAP-Φ-001 | `G6GEM_KAPREKAR_SPEC.md` — pivote P_K | CONGELADA (provisional/congelable) | IMPLEMENTADA | `aeth3r_core/kaprekar.py` | `tests/test_kaprekar.py` (F1–F5, 20/20) | n/d |
| G6GEM-PIVOTS-Φ-001 | `G6GEM_PIVOTS_SPEC.md` — tabla 3 pivotes P_T/P_R/P_K | CONGELADA | N/A (referencia; refiere node_packet/radikal/kaprekar) | `node_packet.py`, `radikal_algebra.py`, `kaprekar.py` | — | n/d |
| Φ-GEN-001 | `GENESIS_SPEC.md` — Génesis (IA operador) | BORRADOR | PARCIAL (solo impl-1: capa integridad HoloNode) | `aeth3r_core/mn3m051n3.py` | `tests/test_mn3m051n3.py` (33 F_HOLO) | 2026-06-15 |
| ETHERIA-Φ-001 | `ETHERIA_CONSTITUTION_v1.0.md` — capa constitucional | CONGELADA (v1.0) | IMPLEMENTADA (declarativa; sello `declarativo_no_forense`) | `aeth3r_core/etheria/{constitution,evidence}.py` | `tests/test_etheria_constitution.py`, `test_evidence_quality.py` | n/d |
| HOLOMEMORY-Φ-001 | `HOLOMEMORY_v0.1_SPEC.md` — reconciliación HoloMemory | CONGELADA (v0.1) | IMPLEMENTADA (ES `mn3m051n3`, no duplicar — Regla 5) | `aeth3r_core/mn3m051n3.py` + `pii_guard.py` | `tests/test_mn3m051n3.py`, `test_pii_guard.py` | n/d |
| G6GEM-LOCAL-Φ-001 | `G6GEM_LOCAL_CENTER.md` — directiva local↔Replit | DIRECTIVA (sello `operativo_declarado`) | N/A | — | — | n/d |
| KAMINO-Z3R0-Φ-001 | `KAMINO_Z3R0_REPLICATION_SPEC.md` — replicación | CONGELADA (sello `spec_replicable`) | PENDIENTE (`pendiente_de_materializacion`; sin Dockerfile/ZIP) | — | — | n/d |
| TRS-Φ-001 | `SPEC_CONSOLIDACION_SUSTRATOS.md` — Tri-Substrate (Frente 1) | BORRADOR ABIERTO (cerrar decisiones §6) | SIN CÓDIGO | — | — | 2026-06-05 |
| MRR-001 | `MAPA_REAL_REPO.md` — inventario forense del repo | REFERENCIA (read-only, verificado) | N/A (inventario) | — | — | 2026-06-05 |
| BITACORA-AUTH-Φ-001 | `BITACORA_AUTH_SPEC.md` — autenticidad de bitácora | BORRADOR (bloqueada: decisión de claves §6) | SIN CÓDIGO | — | F_AUTH-1..5 propuestos | 2026-06-17 |
| EXT-RECON-001 | `EXTERNAL_DOCS_RECONCILED.md` — reconciliación docs externos (+lab hostil 2b↔3b, §5) | REFERENCIA (read-only, sello `forensic-honesty`) | N/A (catálogo externo; no se implementa) | — | — | 2026-06-19 |
| BLACKOUT-Φ-001 | `PROMPT_MAESTRO_REPLICACION.md` — prompt maestro de replicación ante blackout | REFERENCIA (semilla de reconstrucción; no es spec falsable) | N/A (documento; el repo manda si sobrevive) | — | — | 2026-08-15 |
| RUNBOOK-BLACKOUT-Φ-001 | `RUNBOOK_BLACKOUT_BACKUP.md` — runbook operativo de backup físico ante blackout | DIRECTIVA (operativa; acompaña a `scripts/blackout_backup.py`) | N/A (runbook; se ejecuta, no se implementa como módulo) | `scripts/blackout_backup.py` | — | 2026-08-15 |

## Documentos fundacionales (sin barcode Φ)

| Nombre / archivo | Rol | Estado |
|---|---|---|
| `META_CONTRACT_v0.md` | Constitución — 10 cláusulas axiomáticas filosóficas (capa más alta) | Fundacional, no se ajusta al código |
| `AETH3R_META_CONTRACT_v0.md` | Puente de implementación — legacy↔arquitectura viva, 4 capas | Operativo, se actualiza con el código |
| `metakernel_spec.md` | Spec mínima operativa v8.0 | Vigente |
| `COMPRESSION_AUDIT.md` | Inventario forense (Fase A) | Referencia |

> **No-spec (excluidos del catálogo):** `STELE_MEMORY.md` (bitácora), `GOTCHAS.md` (catálogo
> de gotchas), `CHANGELOG.md`, `FINAL_REPORT.md`/`AETHER_OS_TECHNICAL_REPORT.md` (informes),
> `PLANTILLA_ESTELA.md` (plantilla), `BASE_RADIKAL.md`/`MANUAL_ARQUITECTURA.md` (docs de
> producto/manual), `archive/` (histórico). No son especificaciones falsables.

---

### Notas forenses
1. **Cabeceras stale (Estado spec ✗ Estado impl):** `G6GEM_ADAPTER_SPEC.md` declara "código:
   no implementado" y `C2_2_SPEC.md` declara "implementación NO iniciada", pero ambos tienen
   código y tests reales en el repo. Este índice refleja la **realidad del filesystem** en la
   columna "Estado impl". **No se tocaron las specs** (fuera de alcance: orden explícita de no
   modificar specs); corregir esas cabeceras queda como deuda documental menor.
2. Índice generado leyendo cabeceras y mapeando contra `replit.md` ("Where things live") y
   `tests/`. Si una fila y su doc se contradicen, **gana el código/tests reales**.
