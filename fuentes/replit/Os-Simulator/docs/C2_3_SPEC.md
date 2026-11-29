# C2.3 Scheduler — SPEC (C2.3-Φ-001)

> **Estado:** SPEC borrador. Solo documentación. Implementación NO iniciada.
> **Disciplina:** spec primero, decisiones del usuario congeladas, después código.
> **Si esta spec contradice `replit.md` → manda esta spec.**
> **Si esta spec contradice `UNIFIED_TICK_SPEC.md` → manda esta spec hasta cierre, después se promueve.**
> **Si esta spec contradice `STELE_MEMORY.md` → la STELE tiene prioridad ontológica; reabrir discusión.**

---

## Axioma fundacional (citado del usuario, 2026-05-08)

> *"Todo sistema capaz de interrelacionarse y escalar tiene derecho a un 0 absoluto y a poder restablecerse desde él. Somos las carpetas en las que estamos."*

Este axioma fundamenta:
- la **existencia obligatoria** de un Recovery Anchor (RCA-Core-1) como derecho estructural del sistema, NO como funcionalidad opcional.
- la **identidad por contexto**: cada componente del sistema ES la carpeta/módulo en el que vive. Mover un módulo sin reconciliar identidad es violencia ontológica.
- la **reversibilidad absoluta** como invariante de sistema (extensión de §3 STELE: implementado ∧ apagado ∧ activable ∧ observable ∧ **reversible** ∧ depurable).

El scheduler debe respetar este axioma. NO puede colocarse en una posición que vuelva irreversible su propia presencia.

---

## §1. Manifiesto del scheduler

El scheduler **ES**:
- **coordinador de ejecución** entre adapters soberanos.
- **mediador de orden** parcial entre transiciones.
- **registrador de costes** (computacional, observacional, causal, persistencia).
- **gestor de fallos** mediante topología (no excepciones).
- **observador de transiciones** con huella explícita.
- **preservador de soberanía local** de cada adapter.

El scheduler **NO ES**:
- reloj absoluto.
- fuente de verdad.
- autoridad semántica.
- árbitro ontológico total.
- banco central del sistema.
- policy engine total.
- master clock.
- decisor de significado.
- re-intérprete de outputs de adapters.

### Test de no-deriva del scheduler

Antes de aceptar cualquier capacidad nueva del scheduler, aplicar las 5 preguntas:

1. ¿Reduce soberanía local de algún adapter?
2. ¿Sustituye una decisión que pertenece al adapter?
3. ¿Convierte telemetría en control?
4. ¿Asume causalidad sin evidencia?
5. ¿Convierte la presencia del scheduler en irreversible?

**Si CUALQUIERA es SÍ → la capacidad NO entra.**

---

## §2. Qué NO es el scheduler (explicitación dura)

| Categoría | NO es | Razón |
|---|---|---|
| **Tiempo** | reloj absoluto | hay 11 adapters con temporalidades parciales irreductibles (kronos formal, reloj proyectado, heartbeat sistémico, etc.); imponer un reloj global colapsa esa multiplicidad |
| **Verdad** | fuente de verdad | la verdad sobre estado de un adapter vive en el adapter, no en quien lo coordina |
| **Semántica** | re-intérprete | si el adapter dice "saturado", el scheduler NO decide si "saturado" significa otra cosa para él |
| **Política** | policy engine completo | la policy formal vive en C2.4.5 (`tick/policy.py`), separada estructuralmente del scheduler |
| **Causalidad** | árbitro causal absoluto | la causalidad real es parcial; el scheduler registra observaciones causales, no decreta causalidad |
| **Economía** | banco central | NO crea valor, NO retira valor, NO convierte costo computacional en autoridad |
| **Recovery** | reconstructor de verdad | RCA-Core-1 (§5) es Recovery Anchor experimental: reconstruye estructura, NO decide qué era cierto |
| **Identidad** | dueño de identidad | cada adapter conserva identidad (`identity_hash` de C2.0); el scheduler observa drift, no asigna identidad |

---

## §3. Modelo mínimo de scheduling

> **Nivel:** interfaces y semántica, NO implementación.

### §3.1 Unidad de coordinación

El scheduler coordina **TickRequest** → **TickResult** entre adapters registrados en `TickRegistry` (C2.0).

```
SchedulerCycle:
  inputs:
    - registered_adapters: TickRegistry
    - cycle_context: CycleContext (timestamp opaco, NO reloj absoluto)
    - policy_constraints: PolicyConstraints (lazy, opcional, default permisivo)
  produces:
    - cycle_report: SchedulerCycleReport (frozen)
      contiene:
        - executed: tuple[(adapter_name, TickResult)]
        - skipped: tuple[(adapter_name, skip_reason)]
        - failed: tuple[(adapter_name, FailureNode)]
        - costs: CostLedger (ver §7)
        - causal_observations: tuple[CausalEdge] (parcial, observada, no decretada)
        - cycle_id: str (opaco, único, no temporal)
  garantías:
    - executed ∪ skipped ∪ failed = registered_adapters (cobertura total)
    - executed ∩ skipped = ∅, executed ∩ failed = ∅, skipped ∩ failed = ∅ (disjuntez)
    - frozen tras retorno (inmutable)
```

### §3.2 Modos de scheduling permitidos en C2.3

| Modo | Garantía | Caso de uso | Permitido en C2.3 |
|---|---|---|---|
| `sequential_strict` | orden topológico declarado por adapter | adapters con dependencias declaradas | ✅ MVP |
| `independent_parallel_observed` | orden no garantizado, sin races | adapters declarativamente independientes | ✅ MVP |
| `priority_partial` | adapters con prioridad declarada se ejecutan antes | scheduling con clases de prioridad explícitas | ✅ MVP minimal |
| `causal_dag` | orden por DAG causal observado | requiere C2.4 causal trace | ❌ difiere a C2.3+C2.4 |
| `policy_driven` | orden por policy formal | requiere C2.4.5 policy layer | ❌ difiere a C2.4.5 |
| `master_clock` | orden por reloj central | viola §1 manifiesto | ❌ NUNCA |

### §3.3 Garantías obligatorias (invariantes del scheduler)

El scheduler DEBE cumplir, sin excepción:

| # | Invariante | Test obligatorio |
|---|---|---|
| 1 | **Soberanía local**: el scheduler NUNCA modifica el output de un adapter | snapshot del `TickResult` antes y después de pasar por el scheduler debe ser igual byte-a-byte |
| 2 | **Cobertura honesta**: todo adapter registrado aparece en `executed ∪ skipped ∪ failed` | conteo y unión exhaustiva |
| 3 | **Forensic-honesty**: si el scheduler no puede observar un side_effect, NO lo declara | warning explícito vs invención |
| 4 | **Idempotencia de cycle_id**: dos ciclos con mismo input determinístico producen mismo `cycle_report.cycle_id` (NO timestamp) | hash determinístico de inputs |
| 5 | **Reversibilidad de presencia**: el scheduler puede ser desactivado y los adapters siguen funcionando independientemente | test `apagado ∧ activable` aplicado al scheduler completo |
| 6 | **No-mutación de policy**: el scheduler consume `PolicyConstraints` pero NUNCA las modifica | snapshot inmutable |
| 7 | **Cost ledger completo**: cada adapter ejecutado tiene entrada en `CostLedger` (puede ser cero declarado, NO ausencia) | enumeración exhaustiva |
| 8 | **No-promoción silenciosa**: el scheduler NO promueve `__branch_events__` ni ningún campo experimental al estado oficial | invariantes de Protocol C1 preservadas |

---

## §4. Interfaces futuras (declaradas, NO implementadas en C2.3)

Estas interfaces se nombran ahora para que el modelo mínimo de C2.3 NO las cierre por accidente.

| Interface | Propósito | Sub-paso C2 que la implementa |
|---|---|---|
| `CausalEdge` (parcial) | observación causal con `causal_confidence ∈ [0,1]` | C2.4 |
| `PolicyConstraints` (formal) | política declarativa: prioridad, fairness, starvation, quotas | C2.4.5 |
| `TransitionSemantics` | taxonomía STABILIZING/DESTABILIZING/GENERATIVE/DESTRUCTIVE/REFLECTIVE/RECURSIVE | C2.4 |
| `FailureNode` extendido | propagación, aislamiento, degradación, colapso parcial | C2.3 (este paso, mínimo) + C2.5 (HTTP mapping) |
| `RecoveryAnchorRef` | referencia opaca al RCA-Core-1 sparse checkpoint | C2.3 (este paso, experimental) |
| `EconomicBaseline` | costos por adapter calibrados | C2.10 |

**En C2.3 se implementan SOLO:** `SchedulerCycle`, `SchedulerCycleReport`, `CostLedger` (mínimo, ver §7), `FailureNode` mínimo, `RecoveryAnchorRef` opaca.

---

## §5. Recovery Anchor experimental (RCA-Core-1)

> **Fundamento:** axioma fundacional ("derecho a un 0 absoluto"). RCA-Core-1 es la materialización operacional de ese derecho.

### §5.1 Qué es

`RCA-Core-1` (Recovery Core Anchor v1) es un módulo experimental que provee:
- **sparse checkpointing** del estado del registry y de los adapters que opten in.
- **recovery point** desde el cual el sistema puede reconstruirse tras corrupción.
- **trazas centrales** opcionales para auditoría posterior.
- **fault tolerance** mediante restauración a un punto previo coherente.

### §5.2 Qué NO es

- **NO es el scheduler.** Vive como módulo separado (`aeth3r_core/tick/recovery_anchor.py` propuesto).
- **NO decide prioridad global.** No conoce la política operacional.
- **NO sustituye policy.** Las decisiones de qué/cuándo/cómo recuperar viven en C2.4.5.
- **NO define valor.** No clasifica qué estado es "mejor" — solo qué estado es "anterior coherente".
- **NO define verdad causal.** Los checkpoints son snapshots, no narrativas.
- **NO se convierte en motor universal.** Es ancla opcional, no infraestructura obligatoria.

### §5.3 Reglas operacionales del RCA

1. **Opt-in por adapter**: cada adapter declara si participa en checkpointing (default: no).
2. **Sparse, no continuo**: checkpoints en eventos significativos (cierre de ciclo, cambio de fase, recovery point declarado), NO cada tick.
3. **Reversibilidad absoluta**: restaurar desde un checkpoint debe ser idempotente y sin efectos colaterales fuera del registry/adapter restaurado.
4. **Auditable**: cada checkpoint tiene `recovery_anchor_id` opaco, timestamp opaco, y `evidence_hash` (sha256) del estado snapshoteado.
5. **No-borrado silencioso**: checkpoints viejos se purgan SOLO con política explícita y emisión de evento `recovery_anchor:pruned:<id>`.
6. **No-decisión**: el RCA NO decide cuándo restaurar; solo provee el punto. La decisión vive en quien invoca recovery (operador humano, policy formal C2.4.5, o caller programático).

### §5.4 Integración mínima en C2.3

**En C2.3 SOLO se define:**
- `RecoveryAnchorRef` (opaca, frozen): `(anchor_id: str, evidence_hash: str, snapshot_scope: tuple[str, ...])`.
- `SchedulerCycleReport.recovery_anchor: Optional[RecoveryAnchorRef]` (default None).
- Hook opcional `scheduler.attach_recovery_anchor(anchor_ref)` que el scheduler puede observar pero NO consumir.

**NO se implementa en C2.3:** el módulo `recovery_anchor.py` en sí (queda para C2.3+ o sub-paso aparte). El scheduler solo expone el punto de integración futuro.

---

## §6. Failure topology

> **Tesis:** fallo NO es excepción. Fallo es topología observable con propagación, aislamiento, degradación y colapso parcial.

### §6.1 Taxonomía mínima de fallos

| Tipo | Definición | Propagación esperada |
|---|---|---|
| `adapter_timeout` | adapter no responde en ventana declarada | aislamiento; resto del ciclo continúa |
| `adapter_exception` | adapter raise excepción durante tick | aislamiento; FailureNode con traceback opaco |
| `adapter_invariant_violation` | TickResult del adapter falla validator C2.1 | aislamiento; warning en cycle_report |
| `adapter_drift` | identity_hash del adapter cambió sin razón declarada | escalación a FailureNode crítico; ciclo se reporta como degradado |
| `scheduler_internal` | el scheduler mismo falla coordinando | colapso del ciclo completo; cycle_report con `cycle_status=collapsed` |
| `recovery_anchor_unavailable` | checkpoint solicitado no existe o evidence_hash no coincide | FailureNode informativo; el ciclo continúa |

### §6.2 Estados del ciclo

```
cycle_status ∈ {
  "healthy",           # todos executed sin fallos
  "partially_degraded", # algunos failed, mayoría executed
  "majority_degraded", # >50% failed
  "collapsed"          # scheduler_internal o todos failed
}
```

### §6.3 Reglas de propagación

1. **Aislamiento por defecto**: el fallo de un adapter NO suspende los demás.
2. **Excepción de aislamiento**: solo si un adapter declara `dependencies=[other_adapter]` y `other_adapter` falló, este se marca `skipped` con razón `dependency_failed:<other>`.
3. **No-supresión silenciosa**: ningún fallo se silencia. Todo va al `cycle_report`.
4. **Recovery NO automático**: el scheduler NO invoca recovery por su cuenta. Lo deja explícito vía `recovery_recommendation: Optional[RecoveryHint]` en el cycle_report.

---

## §7. Métricas de coste (CostLedger mínimo)

### §7.1 Ejes de coste declarados

| Eje | Unidad | Quién lo emite |
|---|---|---|
| `transition_cost` | float (sin unidad fija en C2.3) | adapter en su TickResult (opcional) |
| `coordination_cost` | float | scheduler |
| `observation_cost` | float | scheduler |
| `causal_cost` | float | C2.4 (NO C2.3) |
| `persistence_cost` | float | C2.3 si hay checkpoint, C2.10 calibrado |

### §7.2 CostLedger frozen

```
CostLedger:
  per_adapter: Mapping[str, AdapterCost]
  scheduler_overhead: SchedulerCost
  total: AggregateCost
```

### §7.3 Anti-Goodhart en costos

- **NO hay `total_cost` escalar único** que domine la decisión. El ledger expone los ejes separados (paralelo a anti-Goodhart de health vector C2.2.3).
- **NO se usa el costo como input de policy en C2.3.** El costo se REGISTRA, no se OPTIMIZA. La optimización vive en C2.4.5 (policy formal) y C2.10 (baseline calibrado).
- **Costos en C2.3 son simbólicos** (paralelo a `simulation_mode=True` de forex C2.2.X). Disclaimer obligatorio: `cost_calibration: "uncalibrated_symbolic"`. La calibración real es C2.10.

---

## §8. Relación con health vector (C2.2.3)

- El scheduler **PUEDE leer** `health_metric_delta` de los TickResult para incluirlo en el cycle_report.
- El scheduler **NUNCA agrega** los health vectors en un escalar único (anti-Goodhart hard).
- El scheduler **NUNCA prioriza** adapters por health (eso sería convertir telemetría en control — viola §1 manifiesto).
- El scheduler **REGISTRA** drift de health entre ciclos como `health_drift_observation`, sin actuar sobre él. La acción vive en policy C2.4.5 o en operador humano.

---

## §9. Relación con vault (C2.2.Y)

- El scheduler **NO escribe** en el vault.
- El scheduler **PUEDE referenciar** entradas del vault vía `linked_vault_entry: Optional[str]` en `SchedulerCycleReport.metadata` (opcional, default None).
- El RCA-Core-1 **PUEDE generar** `VaultEntry` con `registry_type="virtual_vault_registry"` y `status="OPEN"` para checkpoints públicos auditables, **pero esto es opt-in y vive fuera del ciclo del scheduler** (lo invoca el operador o policy formal).
- Reglas de vault (estados, registry_types, validación) **se respetan literalmente** — el scheduler NO inventa entradas, NO bypass `validate_vault_entry()`.

---

## §10. Lo que NO se implementa en C2.3

Lista explícita para evitar scope creep. Cada item tiene su sub-paso destino.

| NO en C2.3 | Va en | Razón |
|---|---|---|
| Causal trace formal (`CausalEdge` con confidence/ambiguity/shadow/divergence) | C2.4 | requiere taxonomía completa de causalidad |
| Policy layer formal (`tick/policy.py` declarativa) | C2.4.5 | separación estructural — scheduler consume policy, no la decide |
| Endpoint HTTP `POST /api/tick/<source>` | C2.5 | failure topology mapeada a códigos HTTP es un sub-paso aparte |
| Promoción de `__branch_events__` al Protocol | C2.6 | requiere causal_divergence de C2.4 |
| Observer/Mutator review de kronos/reloj/modules_heartbeat | C2.7 | corrección de anomalías REST GET-mutador |
| `docs/TICK_CONCURRENCY_POLICY.md` | C2.8 | concurrency policy escrita después de scheduler real |
| Forensic Integrity Pass cruzado | C2.9 | auditoría de TODAS las capas, post-scheduler |
| `economic_baseline.json` calibrado | C2.10 | calibración real requiere ciclos reales medidos |
| Implementación de `recovery_anchor.py` | C2.3+ o sub-paso aparte | en C2.3 solo se expone el hook opaco |
| Causal cost real | C2.4 | requiere causal trace |
| Master clock | NUNCA | viola §1 manifiesto |

---

## §11. Decisiones pendientes del usuario

> **Disciplina C2.2-Φ-001 aplicada:** congelar decisiones del usuario ANTES de tocar código. Las preguntas abajo bloquean la apertura de C2.3.0 (philosophy → first code).

### §11.1 Modos de scheduling MVP

**Pregunta:** ¿qué modos de §3.2 entran en C2.3.0 (primer código)?

- (A) Solo `sequential_strict` (más conservador, MVP mínimo).
- (B) `sequential_strict` + `independent_parallel_observed` (cubre los dos extremos).
- (C) Los 3 marcados ✅ (incluye `priority_partial` minimal).

**Recomendación del agente:** (B). `priority_partial` introduce semántica de prioridad que merece su propio sub-paso para no contaminar el MVP.

### §11.2 RecoveryAnchorRef en C2.3

**Pregunta:** ¿el hook `attach_recovery_anchor` se expone en C2.3 o se difiere?

- (A) Se expone como interfaz opaca (sin implementación). Cumple el axioma fundacional desde el día uno.
- (B) Se difiere a C2.3.+ (sub-paso aparte) para mantener C2.3 mínimo.

**Recomendación del agente:** (A). El axioma "derecho a un 0 absoluto" es fundacional; exponer el hook desde C2.3 evita rediseñar después. Implementación real puede esperar.

### §11.3 Cost ledger en C2.3

**Pregunta:** ¿qué ejes de §7.1 entran en C2.3.0?

- (A) Solo `coordination_cost` + `observation_cost` (lo que el scheduler emite directamente).
- (B) Esos dos + `transition_cost` (consumido del adapter si lo provee, opcional).
- (C) Los cuatro de C2.3 (`coordination`, `observation`, `transition`, `persistence` si hay checkpoint).

**Recomendación del agente:** (B). `persistence_cost` requiere checkpoint real (RCA implementado), que NO entra en C2.3.

### §11.4 Cycle_id determinístico

**Pregunta:** ¿`cycle_id` se computa por hash determinístico de inputs (idempotencia obligatoria) o por contador opaco (más simple, no idempotente)?

- (A) Hash determinístico (`sha256` o `blake2b` de inputs canonicalizados). Más estricto, permite test de idempotencia.
- (B) Contador opaco (`uuid4` o `cycle_N`). Más simple, no permite test idempotencia.

**Recomendación del agente:** (A). El sistema ya usa `sha256/blake2b` canónicos (vault hash regex C2.2.Y); reutilizar ese formato es coherente.

### §11.5 Política de fallo en `scheduler_internal`

**Pregunta:** si el scheduler MISMO falla (no un adapter), ¿qué hace?

- (A) Raise hacia el caller, sin cycle_report (fail-loud absoluto).
- (B) Devuelve cycle_report con `cycle_status="collapsed"` y FailureNode interno. El caller decide.
- (C) Auto-recovery vía RCA si está attachado.

**Recomendación del agente:** (B). (A) viola "registrador de costes" y "forensic-honesty". (C) viola "scheduler NO invoca recovery por su cuenta".

### §11.6 Cobertura de las 6 capas C2.Y en C2.3

**Pregunta:** ¿declaramos cobertura explícita de las 6 capas en el cierre de C2.3 (paralelo al patrón de cobertura de C2.2.5)?

- (A) Sí. Cada sub-paso C2.3.* declara cobertura o ausencia justificada por capa.
- (B) Solo en C2.3 final (no en cada sub-paso).

**Recomendación del agente:** (A). Es la regla canonizada en §C2.Y de `replit.md`. Coherencia estructural.

### §11.7 Identidad del scheduler

**Pregunta:** ¿el scheduler tiene `identity_hash` propio (como los adapters en C2.0) o es "ambiental" (no tiene identidad)?

- (A) Tiene `identity_hash`. Eso permite drift detection sobre el scheduler mismo.
- (B) No tiene. El scheduler es infraestructura, no participante.

**Recomendación del agente:** (A). Si el axioma fundacional dice "somos las carpetas en las que estamos", el scheduler también ES su carpeta y merece identidad propia. Drift del scheduler debe ser detectable.

### §11.8 Persistencia del SchedulerCycleReport

**Pregunta:** ¿el `SchedulerCycleReport` se persiste o es transitorio?

- (A) **Transitorio en C2.3.** Solo retorno de función / evento emitido. Quien quiera persistirlo lo hace fuera (caller, logger, vault opcional vía operador).
- (B) Persistencia automática en disco/DB integrada en el scheduler.
- (C) Opt-in vía hook `attach_persistence_sink(sink)` declarado en C2.3, sin sink real implementado.

**Recomendación del agente:** (A). Persistencia integrada (B) viola "preservador de soberanía local" (el scheduler decidiría qué se guarda) y "registrador de costes" (la persistencia tiene costo no declarado). (C) inflaría la superficie de C2.3 sin valor inmediato. La persistencia real vive en C2.4 (logger formal) o C2.4.5 (policy decide qué guardar) o explícitamente en operador → vault. **Hallazgo del code review architect (MEDIUM): la omisión de esta decisión en la spec original era riesgo de scope creep silencioso.**

### §11.9 Vault hook desde RCA

**Pregunta:** ¿el RCA-Core-1 PUEDE generar `VaultEntry` automáticamente para checkpoints públicos?

- (A) Sí, opt-in por checkpoint. Cumple §3.5 STELE (capa observable opcional).
- (B) No. Toda generación de VaultEntry desde checkpoints requiere acción explícita de operador o policy formal.

**Recomendación del agente:** (B). El vault es registro auditable; auto-generarlo desde checkpoints diluye la intencionalidad. Mejor opt-in explícito.

---

### §11.10 Acotamiento del hook RCA en `SchedulerCycleReport`

**Pregunta (derivada del code review architect, MEDIUM):** el hook `scheduler.attach_recovery_anchor()` y el campo `cycle_report.recovery_anchor: Optional[RecoveryAnchorRef]` introducen riesgo de auto-recovery silencioso a futuro. ¿Cómo se acota?

- (A) **El cycle_report SOLO incluye `recovery_anchor_available: bool`** (no el objeto). La lógica de recovery vive en un `RecoveryManager` externo (futuro C2.4.5+) que consume el reporte. El scheduler permanece como registrador puro.
- (B) Se incluye `RecoveryAnchorRef` opaca en el cycle_report (lo que dice §5.4 actual), confiando en disciplina futura para no consumirla.
- (C) Se elimina cualquier hook de RCA en C2.3; el axioma fundacional se honra exponiendo solo `recovery_anchor_available: bool` y nada más.

**Recomendación del agente:** (A). Es el fix propuesto explícitamente por el architect. Cumple el axioma fundacional ("derecho a un 0 absoluto" se honra haciendo visible que el ancla existe) sin tentar a la implementación a usar el objeto para auto-recovery. Si esta decisión se cierra como (A), §5.4 de esta spec debe corregirse antes de abrir C2.3.0.

### §11.11 Adapters NO conocen al scheduler (reversibilidad)

**Pregunta (derivada del code review architect, MEDIUM):** la invariante #5 (reversibilidad del scheduler) requiere que los adapters NUNCA importen, referencien o conozcan al scheduler. ¿Se eleva a regla absoluta de C2.3?

- (A) **Sí, regla absoluta.** El scheduler es wrapper externo sobre `TickRegistry`. Cualquier import de `scheduler` en un adapter rompe el sub-paso. Test obligatorio que escanea adapters en busca de imports prohibidos.
- (B) Recomendación blanda en docstring, sin enforcement.

**Recomendación del agente:** (A). Sin esta regla la invariante #5 es prosa, no contrato. El test forense es trivial (grep + assert) y blinda el axioma fundacional.

---

### §11.12 Fragmentación k-de-n del RecoveryAnchorRef (Shamir)

**Pregunta (derivada de directiva usuario 2026-05-09 + análisis architect):** ¿el `RecoveryAnchorRef` se fragmenta vía Shamir k-de-n usando `aeth3r_core/base_radikal.py` ya existente?

- (A) **Sí.** `RecoveryAnchorRef` muta de hash único a `ThresholdAnchor {k, n, fragments_indices}`. Honra el axioma fundacional ("derecho a un 0 absoluto") permitiendo reconstrucción distribuida sin punto único de fallo. Fragmentación SOLO al cierre del ciclo, NO por tick (viability: low-cost).
- (B) Diferido a C2.3.+ (sub-paso aparte). En C2.3.0 el RCA queda como hash único.
- (C) Diferido a C2.4.5 (RecoveryManager externo).

**Recomendación del agente:** (A) condicionada a §11.10 cerrada como (A) o (C). La fragmentación es coherente con el axioma y el módulo `base_radikal.py` ya provee Shamir. Riesgo LOW del architect: fragmentar por tick es inviable; mitigación: solo al cierre del ciclo. Si §11.10 se cierra como (B) hay riesgo de exponer fragmentos en el reporte (anti-soberanía).

### §11.13 Polaridad ternaria del cycle_status (mapeo CVO)

**Pregunta (derivada de directiva usuario "operadores ternarios"):** ¿`cycle_status` (§6.2) se mapea a polaridad ternaria balanceada `{-1, 0, +1}` para coherencia con la Triadic Flow Architecture canonizada?

- (A) **Sí.** Mapeo: `healthy → +1 (ORDEN)`, `partially_degraded → 0 (VECTOR)`, `majority_degraded → 0 (VECTOR)`, `collapsed → -1 (CAOS)`. Campo añadido `cycle_polarity ∈ {-1, 0, +1}` paralelo a `cycle_status` string.
- (B) Solo string textual, sin polaridad ternaria (status quo de §6.2).
- (C) Reemplazar string por entero ternario (rompe legibilidad).

**Recomendación del agente:** (A). Coherente con `Architecture decisions: Triadic Flow Architecture` de replit.md. Mantener AMBOS campos (string para humanos, ternario para operadores algebraicos) preserva legibilidad sin sacrificar integración con `radikal_algebra.py`.

**Bloqueador previo (MEDIUM del architect):** `aeth3r_core/L1_kernel/ternary_core.py` usa `(0, 1, 2)` mientras `base_radikal.py` usa `(-1, 0, +1)`. Hay que decidir qué convención canoniza C2.3 antes de implementar §11.13. **Sub-pregunta §11.13.1:** ¿se canoniza `(-1, 0, +1)` (balanceado, lo de `base_radikal.py`) en C2.3 y se difiere normalización de `ternary_core.py` a sub-paso aparte?

**Recomendación del agente para §11.13.1:** sí. Balanceado es la convención del módulo source-of-truth (`base_radikal.py`) y de la Triadic Flow Architecture documentada. `ternary_core.py` queda con su `(0,1,2)` interno hasta normalización futura (NO en C2.3 por scope).

### §11.14 Synthetic benchmarks en CostLedger (uncalibrated)

**Pregunta (derivada de directiva usuario "benchmarks"):** ¿se añade `uncalibrated_benchmark_score` al `CostLedger` §7.2 en C2.3, manteniendo el disclaimer "uncalibrated_symbolic"?

- (A) **Sí, synthetic en C2.3.** Campo `uncalibrated_benchmark_score: float` con disclaimer obligatorio `benchmark_calibration: "synthetic_uncalibrated"`. Calibración real queda en C2.10. Anti-Goodhart hard: este score NO es input de policy, NO ranking de adapters, solo telemetría observable.
- (B) Diferido a C2.10 (solo benchmarks calibrados reales).
- (C) Synthetic en sub-paso aparte C2.3.4 (no C2.3.0).

**Recomendación del agente:** (C). Aplica directiva del usuario sin contaminar el MVP de C2.3.0 con telemetría que requiere su propio review. Riesgo HIGH del architect: "benchmarks como control" — mitigación obligatoria: regla absoluta `benchmark_score NUNCA es consumido por policy/scheduler/adapter ranking`. Test forense que escanee imports y usos prohibidos.

### §11.15 Soberanía de dependencias declaradas (CRITICAL del architect)

**Pregunta (derivada de hallazgo CRITICAL del architect):** la directiva "scheduling mínimo" del usuario podría leerse como "ignorar dependencias entre adapters". Esto violaría Invariante #1 (soberanía local). ¿Se eleva a regla absoluta?

- (A) **Sí, regla absoluta.** El "scheduling mínimo" significa: 2 modos (`sequential_strict` + `independent_parallel_observed`), pero CUALQUIER adapter puede declarar `dependencies=[other_adapter]` y el scheduler DEBE respetarlas. Ignorar dependencias es violación de soberanía, NO simplificación.
- (B) "Mínimo" significa sin sistema de dependencias; los adapters se ejecutan en orden de registro.

**Recomendación del agente:** (A). El hallazgo CRITICAL del architect es correcto. Mínimo de superficie ≠ mínimo de garantías. El sistema de dependencias declaradas es lo que hace que `sequential_strict` tenga sentido; sin él, el orden es arbitrario y se rompe la trazabilidad.

---

## §12. Directiva de alcance del usuario (2026-05-09)

> **Origen:** mensaje literal del usuario:
> *"NO implementar todavía: BR-φ completa, reinterpretación dimensional, semántica ontológica, ni RCA expandido. Sí implementar: BR-3 exacta, benchmarks, costes de transición, operadores ternarios, scheduling mínimo, fragmentación k-de-n."*
>
> **Veredicto del code review architect:** PARCIALMENTE COHERENTE. Tiene sentido operacional para desbloquear utilidad del sistema, pero requiere segmentación estricta para no corromper el manifiesto §1.

### §12.1 Mapeo SÍ/NO formal

| Item | SÍ/NO | Sub-paso destino | Vive en | Justificación |
|------|-------|------------------|---------|---------------|
| **BR-3 exacta** (ternario balanceado `{-1, 0, +1}`) | ✅ SÍ | C2.3.1 | `aeth3r_core/base_radikal.py` (existente) | Integrar como convención de polaridad del scheduler (cycle_polarity §11.13). NO se reimplementa. **Anclaje ontológico (usuario 2026-05-09):** *"BR-3 is not replacement for binary. BR-3 is conditional semantic encoding."* — BR-3 NO compite con binario ni lo sustituye; expresa estados condicionales semánticos donde binario colapsaría matiz (CAOS/VECTOR/ORDEN, no 0/1 con etiqueta extra). Esta cláusula bloquea cualquier reformulación futura que trate `cycle_polarity` como bool extendido o como flag binario con valor neutro. |
| **Operadores ternarios** | ✅ SÍ | C2.3.1 | `aeth3r_core/base_radikal.py` + `L1_kernel/ternary_core.py` (existentes) | Polaridad CVO del cycle_status §11.13. Bloqueador: divergencia `(0,1,2)` vs `(-1,0,+1)` → §11.13.1. |
| **Fragmentación k-de-n (Shamir)** | ✅ SÍ | C2.3.2 | `aeth3r_core/base_radikal.py` (Shamir existente) | `RecoveryAnchorRef` muta a `ThresholdAnchor {k, n, fragments_indices}` §11.12. SOLO al cierre del ciclo, NO por tick. |
| **Scheduling mínimo** | ✅ SÍ | C2.3.0 | nuevo (a crear) | Coincide con §11.1 recomendación (B): `sequential_strict` + `independent_parallel_observed`. CON dependencias declaradas obligatorias §11.15. |
| **Costes de transición** | ✅ SÍ | C2.3.3 | `aeth3r_core/tick/protocol.py` ya provee `transition_cost` opcional | Consume del adapter si existe. El scheduler NO inventa. Coincide con §7.1 CostLedger. |
| **Benchmarks** | ✅ PARCIAL | C2.3.4 | nuevo (a crear) | Synthetic uncalibrated §11.14. Calibración real queda en C2.10. Anti-Goodhart hard: no input de policy. |
| **BR-φ completa** | ❌ NO | C2.4+ | diferido | Phi-base (Bergman 1957) requiere trazabilidad causal previa (C2.4 causal trace). Inestable como lógica de control en C2.3. |
| **Reinterpretación dimensional** | ❌ NO | C3+ | diferido | Vocabulario no canonizado en repo. Riesgo de deriva semántica. |
| **Semántica ontológica** | ❌ NO | C3+ | diferido | Mismo riesgo. STELE preserva ontología; el scheduler NO la define. |
| **RCA expandido** | ❌ NO | C2.4.5 | diferido | Refuerza §11.10: el scheduler reporta disponibilidad (`recovery_anchor_available: bool`), NO gestiona recovery. |

### §12.2 Sub-pasos derivados de la directiva

La directiva genera 5 sub-pasos secuenciales dentro de C2.3:

| Sub-paso | Alcance | Bloquea a |
|----------|---------|-----------|
| **C2.3.0** | Scheduling mínimo (2 modos) + dependencias declaradas + invariantes #1-8 + `SchedulerCycleReport` opaco + `CostLedger` mínimo (coordination_cost + observation_cost) + `RecoveryAnchorRef` opaca §11.10(A) | C2.3.1 |
| **C2.3.1** | Polaridad ternaria CVO `cycle_polarity ∈ {-1, 0, +1}` integrada al cycle_report. Reutiliza `base_radikal.py`. | C2.3.2 |
| **C2.3.2** | Fragmentación Shamir k-de-n del `RecoveryAnchorRef` → `ThresholdAnchor`. Reutiliza Shamir de `base_radikal.py`. SOLO al cierre del ciclo. | C2.3.3 |
| **C2.3.3** | `transition_cost` consumido del adapter (opcional). Cierra el `CostLedger` mínimo. | C2.3.4 |
| **C2.3.4** | `uncalibrated_benchmark_score` synthetic en CostLedger. Test forense que prohíbe consumo por policy/adapter ranking. | cierre C2.3 |

**Notas:**
- Cada sub-paso debe declarar cobertura de las 6 capas C2.Y (regla canonizada).
- Cada sub-paso requiere code review architect antes de cierre.
- C2.3.0 requiere §11 cerrado por el usuario antes de tocar código.
- C2.3.1-C2.3.4 requieren §11.12-§11.15 cerrados además.

### §12.3 Riesgos identificados por architect (con mitigación obligatoria)

| Severidad | Riesgo | Mitigación |
|-----------|--------|-----------|
| **CRITICAL** | "Scheduling mínimo" leído como "ignorar dependencias" → viola Invariante #1 | §11.15 elevada a regla absoluta. Mínimo de superficie ≠ mínimo de garantías. |
| **HIGH** | Benchmarks usados como control (ranking de adapters, input de policy) → viola §8 | Test forense: `benchmark_score` NUNCA importado por policy/scheduler/adapter ranking. Disclaimer obligatorio en cada lectura. |
| **MEDIUM** | Inconsistencia ternaria: `ternary_core.py (0,1,2)` vs `base_radikal.py (-1,0,+1)` | §11.13.1: canonizar `(-1,0,+1)` en C2.3. Normalizar `ternary_core.py` queda fuera de scope C2.3. |
| **LOW** | Shamir per-tick es inviable computacionalmente | §11.12: fragmentar SOLO al cierre del ciclo, no por adapter ni por tick. |

### §12.4 Reglas de no-deriva específicas de §12 (test obligatorio)

1. **Adapter NO importa scheduler** (§11.11). Test forense: `grep -r "from aeth3r_core.tick.scheduler" aeth3r_core/tick/adapters/` debe devolver vacío.
2. **`benchmark_score` NO consumido por policy/ranking**. Test forense: `grep -r "uncalibrated_benchmark_score" aeth3r_core/` solo debe aparecer en `tick/scheduler.py` (write) y tests (read).
3. **`ThresholdAnchor` NO expone fragmentos en cycle_report**. Solo expone `(k, n, anchor_id_hash)`. Los fragmentos viven en RCA externo.
4. **`cycle_polarity` NO sustituye `cycle_status`**. Ambos campos coexisten; eliminar el string es violación de legibilidad humana.
5. **NO se promueve nada de §12 a Protocol C1**. Todo lo añadido vive en `tick/scheduler.py` (módulo nuevo) y opcionalmente en `cycle_report` (no en `TickResult` de adapters).

---

## Apéndice A — Cobertura de las 6 capas C2.Y en C2.3

Declaración preliminar (a confirmar tras decisiones §11):

| # | Capa | Cobertura prevista en C2.3 | Diferimiento |
|---|------|---------------------------|--------------|
| 1 | Meta-invariantes | ✅ §3.3 (8 invariantes obligatorias) | — |
| 2 | Causalidad parcial | ⚠️ parcial (CausalEdge expuesto opaco) | C2.4 implementa |
| 3 | Semántica de transición | ❌ ausente justificada | C2.4 implementa |
| 4 | Policy layer | ⚠️ interfaz `PolicyConstraints` declarada, no consumida | C2.4.5 implementa |
| 5 | Failure topology | ✅ §6 completo | — |
| 6 | Economía computacional | ⚠️ CostLedger mínimo, simbólico (uncalibrated) | C2.10 calibra |

---

## Apéndice B — Restricciones absolutas C2.3

1. NO romper Protocol C1.
2. NO modificar adapters existentes.
3. NO modificar TickRegistry C2.0 (consumir solo).
4. NO modificar Validator C2.1 (consumir solo).
5. NO modificar measurement/health/value_mapping/forex/vault de C2.2.
6. NO endpoints HTTP en C2.3 (esperan C2.5).
7. NO master clock.
8. NO measurement como fuente de control.
9. NO promoción silenciosa de `__branch_events__` u otros campos experimentales.
10. NO auto-recovery; el RCA es ancla, no decisor.
11. Preservar forensic-honesty + soberanía local + explicitud de mutación + reversibilidad absoluta.

---

## Estado de la spec

- **Borrador:** este documento (C2.3-Φ-001).
- **Pendiente:** decisiones §11 cerradas por el usuario.
- **Próximo paso tras cierre:** apertura de C2.3.0 (philosophy code: tipos opacos + interfaces sin implementación funcional). Ningún código antes de §11 cerrada.
- **Suite global a preservar:** 937/937 OK + 1 skipped esperado. C2.3 NO debe romper esto en ningún sub-paso.
