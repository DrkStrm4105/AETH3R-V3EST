# HoloMemory v0.1 — Spec de reconciliación (HOLOMEMORY-Φ-001)

**Estado:** la capa de integridad YA está implementada en `aeth3r_core/mn3m051n3.py`
(Φ-GEN-001-IMPL-1). Este documento **reconcilia** la directiva TAREA 3 con el código
existente; **no** introduce un módulo nuevo.

**Postura cripto (Regla #0):** `CRYPTOGRAPHICALLY_SECURE = False`. Integridad, NO
autenticidad. Hash-chain sin clave/firma/anclaje. Ver `aeth3r_core/mn3m051n3.py`.

## 1. Decisión de no-duplicación (Regla 5)

La directiva pedía `aeth3r_core/holomemory/{holonode.py, ledger.py}`. **No se crean.**
`mn3m051n3.py` (35 falsadores en `tests/test_mn3m051n3.py`) ya materializa
la capa de integridad del HoloNode v0.3 (sello, poda auditable, verificación de dos
niveles, JSONL). Crear `holomemory/` duplicaría ese módulo y violaría la Regla 5 y la
disciplina anti-duplicación del proyecto. **Decisión: reusar `mn3m051n3.py`.**

## 2. Mapeo directiva → código real

| Directiva TAREA 3 | Real en `mn3m051n3.py` | Nota |
|---|---|---|
| `header` (identidad sellada) | `header` (sellado por `self_hash`) | header más rico (schema_version, hash_algo…); `self_hash` sella todo el header |
| `payload` (masa podable) | `payload` | idéntico |
| `payload_state: full\|pruned` | `lifecycle.payload_state` | vive en `lifecycle` (fuera del sello), no top-level |
| `annotations` (lente mutable) | `navigation` | **`annotations` ≡ `navigation`**: campo mutable NO sellado por diseño (D-HOLO-3) |
| `self_hash = hash(header)` | `self_hash = canonical_digest(header)` | idéntico |
| `payload_digest = hash(payload)` | `header.payload_digest` | idéntico |
| `annotations/payload_state NO rompen self_hash` | `navigation`/`lifecycle` fuera del sello | garantizado por F_HOLO-7 y F_HOLO-9 |

**Por qué no renombrar `navigation`→`annotations`:** `mn3m051n3.py` está cerrado con
falsadores y revisión architect; renombrar churnearía un módulo estable sin ganancia
funcional. Se documenta la equivalencia en lugar de tocar el sello.

## 2.1 Sync controlado v0.3 (decisión chief)

Sync VS Code/Claude → Replit/STELE. **Autoridad operativa: Replit.** Decisión: NO
adoptar la forma de v0.3 externo donde diverge; alinear solo la ETIQUETA de esquema y
documentar las equivalencias. Cambio efectivo = bump documental/controlado, sin churn
de forma.

| Concepto v0.3 (VS Code) | Implementación canónica (Replit) | Acción |
|---|---|---|
| `annotations` (lente mutable) | `navigation` | **Alias.** No se renombra (módulo cerrado, falsadores + architect PASS). |
| `payload_state` top-level | `lifecycle.payload_state` | **No sube a top-level.** `lifecycle` conserva tombstone completo (`payload_state` + `pruned_at` + `pruned_reason`), más rico que v0.3 externo y fuera del sello (D-HOLO-5). |
| esquema v0.3 | `SCHEMA_VERSION` | **Bump** `"0.2"` → `"0.3"` (etiqueta + docstring), forma del nodo intacta. |

**Invariantes que se conservan (no negociables):** `self_hash` sella SOLO el `header`;
PII guard en la ingesta (`build_node`); tombstone `pruned_at`/`pruned_reason`;
`verify_node`/`verify_chain` de dos niveles; falsadores de limitación honesta (F_HOLO-2
no-autenticidad, F_HOLO-9 lifecycle reversible). **Prohibido:** integrar P_K, PostgreSQL
o DataAkai; eliminar el PII guard; presentar nada como criptográficamente seguro
(`CRYPTOGRAPHICALLY_SECURE = False`, Regla #0).

## 3. Falsadores: directiva F_HOLO-* → tests reales

| Directiva | Cubierto por | Estado |
|---|---|---|
| F_HOLO-1 (poda conserva self_hash + digest + lente) | `TestFHolo1PodaVerificable` | OK |
| F_HOLO-2 (digest determinista) | `TestFHolo2NoAutenticidad` + roundtrip JSONL | OK |
| F_HOLO-3 (alterar header rompe verify_node) | `TestFHolo3TamperingIngenuo` | OK |
| F_HOLO-4 (suspendido sin Kaprekar real) | — | **SUSPENDIDO** (Regla 7, ver §5) |
| F_HOLO-5 (PII básica rechazada en INGESTA) | `tests/test_pii_guard.py` (guard aislado) + `TestPiiIngestaConectada` en `tests/test_mn3m051n3.py` (guard conectado a `build_node`) | **IMPLEMENTADO** (guard conectado al sellado) |
| F_HOLO-6 (JSON inválido → error controlado) | `TestFHolo6AuditorRobusto` + `TestFHolo10AuditorRobustoDict` | OK |

(Numeración interna de `test_mn3m051n3.py` difiere; lo que importa es la cobertura
semántica, no el número.)

## 4. PII guard (nuevo, F_HOLO-5)

`aeth3r_core/pii_guard.py` (hoja, stdlib `re`): guardia de **ingesta** que detecta PII
**básica** (email, teléfono, tarjeta, DNI/NIF, SSN, IPv4) y devuelve hallazgos
**redactados**. Es **heurístico, no exhaustivo**: pasar `scan()` NO garantiza ausencia
de PII. El guard NO muta ni sella el payload (disciplina de módulo hoja).

**Conexión al sellado (este paso).** `mn3m051n3.build_node` invoca `pii_guard.scan()`
ANTES de calcular el digest/sello (parámetro `scan_pii=True` por defecto). Si hay
hallazgos lanza `PiiRejectedError` (subclase de `ValueError`, por orden explícita) con
las muestras **redactadas** y el nodo **NO se construye ni se sella** → no llega al
ledger. `scan_pii=False` es un opt-out **explícito y auditable** (no un bypass
silencioso). Es una dependencia HOJA→HOJA (`pii_guard` no importa nada del kernel, sin
ciclo). Esto es un filtro de ingesta heurístico, **NO seguridad criptográfica** (Regla
#0). Falsadores de la conexión real: `TestPiiIngestaConectada` en `tests/test_mn3m051n3.py`.

## 5. Kaprekar diferido (Regla 7)

No se integra P_K/Kaprekar en HoloMemory. No hay contrato explícito Kaprekar↔HoloMemory
y hacerlo sería expansión conceptual. `aeth3r_core/kaprekar/br_mapper.py` **no se crea**.
F_HOLO-4 queda **suspendido** hasta contrato.

## 6. Pendientes

- Tamper-evidencia del ciclo de vida (`lifecycle` fuera del sello → reversible por
  adversario con escritura): exigiría firma/notarización externa (no presumida).
- Persistencia real (append-only en disco/DB): el módulo da `to_jsonl_line`; la
  persistencia es del llamador. PostgreSQL no se implementa todavía (Regla 6).
- Contrato Kaprekar↔HoloMemory (§5).
