# UNIFIED TICK — Especificación (Fase C0)

**Sesión 2026-05-06. Solo especificación. Cero cambios funcionales.**

> *Un tick no es un endpoint: es una transición de fase observable.*

> *Tick = transición de fase + medición de valor + relación agente/usuario*

---

## §0 — Aclaración fundacional: UnifiedTick modela transición, no tiempo

**Sesión 2026-05-07 (spec-only, posterior al cierre del subgrupo B). Cero código.**

Esta sección se añade *antes* de la Tesis original porque cambia cómo se lee TODO lo que sigue en este documento. Es resultado emergente de los pasos C1.1-A → C1.1-B paso 3: durante la implementación de los 5 adapters quedó claro que el contrato que estamos construyendo NO es un contrato de "reloj común" sino un contrato de "transición observable común".

### Tesis fundacional

- **UnifiedTick NO define un reloj maestro.** No hay un `MasterClock`. No hay autoridad temporal universal. Ningún `TickSource` es "el tiempo del sistema".
- **UnifiedTick modela una *transición observable*.** El objeto auditado por el contrato no es "un instante" sino "un paso de un estado a otro estado, observable y declarado".
- **El nombre "tick" se conserva por continuidad léxica e histórica**, no porque el tiempo sea la sustancia del contrato. Renombrarlo (a `Transition`, `Step`, `Pulse`) sería más fiel pero rompería la trazabilidad con el corpus legacy (`tick_id` en logs, endpoints `/tick/*`, vocabulario del usuario). Decisión: nombre "tick" se mantiene; semántica se redefine acá.

### Qué es metadato y qué es sustancia

| Categoría | Campos | Rol |
|-----------|--------|-----|
| **Metadato** | `tick_id`, `timestamp`, `duration_ms` | Identidad, cuándo ocurrió, costo. Útiles para auditoría y observabilidad, **no constituyen** la transición. |
| **Sustancia** | `phase_before` → `phase_after`, `state_delta`, `measurement`, `side_effects`, `events` | Lo que el contrato realmente describe. Si quitás cualquiera de estos, perdés información del acto. |

Verificación interna (evidencia desde los 5 adapters de C1.1-A/B): **ningún adapter usa `ctx.timestamp` para razonar**. Solo lo serializa. La pieza central comparable entre tick y tick es siempre `phase_before/after` + `state_delta`. `duration_ms` se reporta pero no condiciona ninguna lógica. Esto confirma que el tiempo es periférico al contrato actual.

### Frase núcleo

```
Tick = transición observable + medición de dimensión + declaración de acto
```

donde:

- **transición observable** = `phase_before → phase_after` + `state_delta`
- **medición de dimensión** = `measurement` (la dimensión propia del sistema: vitalidad, coordinación, sincronía, valor, resonancia, …)
- **declaración de acto** = `side_effects` (qué tipo de acto fue: `mutated`/`appended`/`triggered`/`emitted`/`persisted`/`read`/`redistributed`/`invoked`)

`events` quedan como "todo lo demás que el adapter necesita comunicar y no encaja en las tres patas" (cristales emitidos, anomalías detectadas, reportes de fase enum como `PHASE_REPORT` del heartbeat, etc.). Son canal abierto; no son sustancia mínima.

### El tiempo como UNA dimensión, no LA dimensión

- Un `TickSource` PUEDE medir tiempo formal (eso harán `kronos` y `reloj` en C1.1-C). Cuando lo haga, el tiempo va en `measurement` como una dimensión más, exactamente igual que `system_vitality` (heartbeat) o `agent_coordination` (vortex).
- **`kronos` y `reloj` no deben asumirse como autoridad temporal universal.** Son fuentes/proyecciones de fase. El kernel necesita fase comparable, no reloj absoluto. El scheduler futuro (C3) PUEDE usarlos como heurística de orden, pero no debe depender ontológicamente de ellos.
- Un tick puede medir, alternativamente: valor (`wallet`), resonancia (`crystal`), coordinación (`vortex`), redistribución/sincronía (`nexus`), vitalidad (`heartbeat`), bifurcación (`trinity-fuga`), tiempo formal (`kronos`/`reloj`). Las 7 son legítimas. Ninguna es "la verdadera".

### Consecuencias inmediatas para C1.1-C y posteriores

1. **Fase es comparable, no absoluta.** Heartbeat ya estableció el patrón en C1.1-B paso 3: `phase_before/after` deben estar en el mismo dominio para ser auditables, pero el dominio NO necesita ser tiempo.
2. **`is_observer` (campo del Protocol que existe pero nunca se usó en serio) se vuelve crítico** cuando entran `kronos`/`reloj`: si "tiempo es solo metadato", entonces leer la fase de un reloj DEBE ser `is_observer=True` y no mutar nada. Cualquier tick que muta NO es observer aunque lo parezca (caso `kronos` actual).
3. **Bifurcación (`trinity-fuga`)** es un caso donde la transición no es 1→1 sino 1→N. El `TickResult` actual asume 1→1. Esto fuerza una decisión de diseño antes de implementar (ver §C1.1-C abajo).
4. **El subgrupo C tiene mayor riesgo arquitectónico que A o B** porque acá el contrato puede tener que extenderse, no solo absorber un sistema más.

### Lo que NO cambia

- El Protocol actual (`TickSource` + `TickContext` + `TickResult`) sigue válido y NO se toca en esta sesión.
- Los 5 adapters ya implementados (A: wallet/crystal; B: vortex/nexus/heartbeat) NO requieren modificación. Su semántica está alineada con esta aclaración aunque se implementaron antes de explicitarla.
- El roadmap C1 → C4 sigue como está. C2 (endpoint unificado) y C3 (scheduler) se mantienen como objetivos.

---

## 0.1 Tesis (pluralidad económico-relacional)

Los ~10 sistemas de tick que existen hoy en AETH3R-OS **NO son deuda técnica a colapsar**. Son una **pluralidad de relojes económico-relacionales**, cada uno midiendo una dimensión distinta del sistema:

| Reloj | Dimensión que mide |
|-------|--------------------|
| `wallet`        | valor interno / saldo / flujo de divisas internas |
| `crystal`       | resonancia / fase armónica de ciclos coprimos |
| `vortex`        | coordinación de agentes / fase de orquestación SSB-Hermes |
| `heartbeat`     | vitalidad sistémica / salud de los 9 órganos en cascada |
| `trinity-fuga`  | bifurcación / coherencia ante saturación de memoria |
| `reloj`/`kronos`| tiempo formal del kernel (RelojIndefinido / Kr0noSync) |
| `nexus`         | sincronía entre capas / redistribución compasiva de energía |

`UnifiedTick` debe **preservar la semántica económica-relacional** de cada uno antes de fusionar nada. Unificar **interfaz** ≠ unificar **significado**. Si los aplastamos en un único reloj plano, perdemos exactamente lo que estábamos construyendo: una **economía temporal de agentes**.

C0 (este documento) define el **contrato común mínimo** que toda fuente de tick debe poder cumplir, **sin renunciar a su semántica propia**.

---

## 1. Inventario completo de ticks existentes

### 1.1 Ticks principales (los 7 declarados)

#### `heartbeat`
| Aspecto | Valor |
|---------|-------|
| Endpoint | `POST /api/heartbeat` (`app.py:1687`) |
| Módulo | `server/master_integration.py:215` → `MasterIntegration.execute_heartbeat()` |
| Input | ninguno (no consume request body) |
| Output | `HeartbeatResult` con `organ_states` (9 órganos), `flows` (8+ value flows), `anomalies_found`, `energy_consumed`, `value_generated` |
| Estado mutable | `heartbeat_count`, `total_value_generated`, `total_energy_consumed`, `active_flows`, `flow_history`, `organ_health[9 órganos]` |
| Fase | derivada del nexus (`ORDEN/CAOS/VECTOR`) |
| Side effects | **pulsa 9 sub-órganos en cascada**: nexus_temporal → quantum_observer → anomaly_detector → ontological_core → hardware_explorer → hermes_engine → hermes_financial → ssb_orchestrator → self_network |
| Toca DB | indirectamente vía sub-pulsos (ssb, financial pueden persistir) |
| Eventos/socket | no directos (cada sub-pulso decide) |
| Dimensión | **vitalidad sistémica** |

#### `vortex`
| Aspecto | Valor |
|---------|-------|
| Endpoint | `POST /api/vortex/advance` (`app.py:1723`) |
| Módulo | `server/ssb_hermes_orchestrator.py:384` → `advance_vortex()` → `VORTEX.advance_tick()` |
| Input | ninguno |
| Output | dict con `tick`, `total_ticks`, `phase`, `phase_progress`, `ssb_balance`, `active_flows`, `total_flow_value`, `sovereignty_credits`, `klein_factor`, `recent_actions` |
| Estado mutable | singleton `VORTEX` (top-level del módulo): `current_tick`, `total_ticks`, `value_flows`, `ssb.sovereignty_credits`, `hermes_state`, `dirac_sacrifices` |
| Fase | `VortexPhase.{ORDEN, TRANSICION, CAOS}` (`server/ssb_hermes_orchestrator.py:16-19`) |
| Side effects | crea `ValueFlow`s con `hashlib.sha256(time.time())` IDs |
| Toca DB | no |
| Eventos/socket | no |
| Dimensión | **coordinación de agentes / fase de orquestación** |

#### `nexus`
| Aspecto | Valor |
|---------|-------|
| Endpoint | `POST /api/nexus-temporal/tick` (`app.py:1088`) |
| Módulo | `server/nexus_temporal.py:244` → `execute_tick(compassion_factor)` |
| Input | `{"compassion_factor": float = 0.5}` |
| Output | `{"result_type", "energy_generated", "clock_state", "crystal", "organs": {...}}` |
| Estado mutable | `nx0_clock` state, `organs[*].energy_reserve/phase/resonance`, `time_crystal_vault` (append) |
| Fase | derivada de `nx0_clock.tick()` |
| Side effects | crea un `TimeCrystal` SHA3-512, **redistribuye energía a todos los organs** (CAOS bonus 1.5x) |
| Toca DB | no |
| Eventos/socket | no directos (browser muestra `[NX0] CRYSTAL EVENT` pero llega vía sub-canal aparte) |
| Dimensión | **sincronía entre capas / redistribución compasiva** |

#### `crystal`
| Aspecto | Valor |
|---------|-------|
| Endpoint | `POST /api/crystal/tick` (`app.py:3195`) y alias `POST /api/time-crystal/tick` (`server/blueprints/bnx_crystal_bp.py:101`) |
| Módulo | `aeth3r_core/time_crystal.py:114` → `tick()` |
| Input | `{"ticks": int [1..100]}` (batch loop) |
| Output | lista de `CrystalEvent` (puede ser vacía) |
| Estado mutable | `tick_count`, `crystal_log`, `crystal_memory` |
| Fase | `phase_state` derivada de `get_phase()` |
| Side effects | si `level == GRAND` ejecuta `_crystallize_epoch()` |
| Toca DB | no |
| Eventos/socket | el cliente recibe `CRYSTAL EVENT` pero el emisor real está en otro path (NX0 socket) |
| Dimensión | **resonancia / fase armónica (ciclos 3,5,7,11)** |

#### `wallet`
| Aspecto | Valor |
|---------|-------|
| Endpoint | `POST /api/wallet/tick` (`app.py:3872`) |
| Módulo | `aeth3r_core/fractal_wallet.py:887` → `tick()` |
| Input | ninguno |
| Output | `get_status()` completo (balances, inventory, hypernav, statistics) |
| Estado mutable | `balance.{pulse, klein, air, glow}` (regeneración + redistribución 1%) |
| Fase | implícita en el modo del wallet |
| Side effects | `_check_klein_spillover()` |
| Toca DB | no (wallet es in-memory) |
| Eventos/socket | no |
| Dimensión | **valor interno / saldo / flujo de divisas internas** |

#### `trinity-fuga`
| Aspecto | Valor |
|---------|-------|
| Endpoint | `POST /api/trinity-fuga/tick` (`app.py:4407`) |
| Módulo | `core/physics/trinity_fuga.py:447` → `process_tick(memory_usage, fear_signal, semantic_input)` (NO existe `tick()` puro; orquesta sub-módulos `groky`, `banach`, `dirac`, `shadow`) |
| Input | `{"memory_usage": float, "fear_signal": Decimal, "semantic_input": str}` |
| Output | shape **anidado** real: `{tick, base, modules: {groky, banach, dirac, shadow}, system_state ('ACTIVE'/'STASIS'), message?, fuga_event?}` — los campos `saturation/phase/division_triggered/spheres_count/resonance_field` viven dentro de `modules.banach` (resultado de `banach.update_saturation()`), no a nivel raíz. |
| Estado mutable | `tick_count` propio + estado mutable de los 4 sub-módulos: `banach.{saturation, phase (UNIFIED/SATURATING/RESONANT/BIFURCATED), spheres[], divisions_count, total_memory_capacity, resonance_field[12]}`, `groky` (stasis), `dirac.process_registry`, `shadow` |
| Fase | enum `SpherePhase` (4 estados) |
| Side effects | si `saturation > 0.95` ejecuta `_execute_division()` (Banach-Tarski split, duplica capacidad) |
| Toca DB | no |
| Eventos/socket | no |
| Dimensión | **bifurcación / coherencia ante saturación** |

#### `reloj` / `kronos` (DOS sistemas distintos)

##### `reloj` (mutador)
| Aspecto | Valor |
|---------|-------|
| Endpoint | `POST /api/reloj/tick` (`app.py:5133`) |
| Módulo | `aeth3r_core/aether_kernel_unified.py` → `kernel.reloj.tick()` (RelojIndefinido) |
| Input | ninguno |
| Output | dict con state del reloj |
| Estado mutable | interno del RelojIndefinido en `aether_kernel_unified` |
| Fase | depende del kernel |
| Side effects | depende del kernel unificado |
| Toca DB | depende del kernel |
| Dimensión | **tiempo formal del RelojIndefinido** |

##### `kronos` (mutador disfrazado de lectura — anomalía REST)
| Aspecto | Valor |
|---------|-------|
| Endpoint | **`GET /api/kronos/tick` (`app.py:3989`)** |
| Módulo | `aeth3r_core/L4_swarm/kronosync.py` → `get_kronos().get_state()` |
| Input | ninguno |
| Output | `sync_factor`, `phase`, `quality`, `phi_pulse`, `tick_count`, `cycle_position`, `time_dilation`, `optimal_for_exchange` |
| Estado mutable | **SÍ muta**: `get_state()` llama internamente `self.tick()` (`kronosync.py:142`), que incrementa `tick_count`, `statistics['total_ticks']`, `statistics['phase_*_time']`, `optimal_windows`, y reescribe `phi_pulse`, `phase`, `last_tick`. |
| Side effects | mutación de contadores y fase del singleton Kr0noSync |
| Toca DB | no |
| Dimensión | **tiempo formal del Kr0noSync (φ-pulse)** |
| ⚠️ Anomalía REST | Es `GET` pero **muta** — viola la semántica HTTP de idempotencia. En `UnifiedTick` debe entrar como `TickSource` mutador (no como `ClockObserver`), y la migración a `POST /api/tick/kronos` (Fase C2) es la oportunidad de corregir el método HTTP. |

### 1.2 Ticks satélite (los que el usuario no listó pero existen)

| Endpoint | Módulo | Función | Dimensión |
|----------|--------|---------|-----------|
| `POST /api/modules/heartbeat` | `server/blueprints/modules_bp.py:183` → `emit_module_heartbeat()` | latido del module_registry | vitalidad de módulos registrados |
| `POST /api/omega/heartbeat` | `server/blueprints/omega_bp.py:23` | latido OmegaP01nT | vitalidad de la red Omega |
| `POST /api/self-network/tick` | `server/blueprints/modules_bp.py:231` → `net.tick()` | tick del protocolo SELF | progreso de encuentros entre SELF |
| `GET /api/symbiosis/pulse` | `app.py:4760` | pulso simbiótico | ¿lectura? Verificar antes de C1 |

**Total ticks reales en el sistema: 11** (no 7). El inventario del usuario era una sub-muestra.

---

## 2. Tabla resumen — qué mide cada uno

| Tick | Dimensión | Mutador | Determinista | Phase explícita | DB |
|------|-----------|:-------:|:------------:|:---------------:|:--:|
| `heartbeat` | vitalidad | sí | no (timestamps + cascada) | derivada | indir. |
| `vortex` | coordinación de agentes | sí | no (sha256 con `time.time()`) | sí (3 estados) | no |
| `nexus` | sincronía entre capas | sí | no (sha de timestamp) | sí (derivada) | no |
| `crystal` | resonancia armónica | sí | sí (ciclos coprimos puros) | sí | no |
| `wallet` | valor interno | sí | sí (Decimal × constantes) | implícita | no |
| `trinity-fuga` | bifurcación / coherencia | sí | parcial (random en `_create_sphere`) | sí (4 estados) | no |
| `reloj` | tiempo formal | sí | depende kernel | depende | depende |
| `kronos` | tiempo formal (φ-pulse) | **sí** (oculto bajo GET) | no (`time.time()` en hot path) | sí | no |
| `modules/heartbeat` | vitalidad módulos | sí | depende | no | no |
| `omega/heartbeat` | vitalidad Omega | sí | depende | depende | depende |
| `self-network/tick` | progreso protocolo SELF | sí | depende | sí (encounter_state) | no |

**Observaciones derivadas**:
1. Sólo `crystal` y `wallet` son **deterministas puros** (ningún `time.time()` ni `random` en hot path).
2. **Ningún tick declara explícitamente sus side-effects** — todos están enterrados en sub-llamadas.
3. **Ningún tick tiene `dry_run`**.
4. `kronos` viola la convención REST: es `GET` pero **muta** (incrementa contadores y cambia fase). Anomalía a corregir en C2.
5. `trinity-fuga` viola determinismo: usa `random.uniform` en `_create_sphere` (línea 262) que se invoca desde `_execute_division` en el tick path, y `process_tick` devuelve un **shape anidado** (`modules.{groky,banach,dirac,shadow}`), no plano.

---

## 3. Interfaz mínima común — `TickSource` Protocol

```python
# aeth3r_core/tick/protocol.py  (PROPUESTO — no implementar en C0)

from typing import Protocol, Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone


class TickSource(Protocol):
    """
    Protocolo que toda fuente de tick debe satisfacer para entrar al
    UnifiedTick.

    NO obliga a unificar la SEMÁNTICA del tick — sólo el contrato I/O.
    Cada implementador conserva su dimensión propia (valor, resonancia,
    coordinación, etc.) en el campo `dimension` y en el shape del
    `state_delta` que devuelve.
    """

    name: str          # ej. "wallet", "crystal", "vortex"
    dimension: str     # ej. "internal_value", "harmonic_resonance",
                       # "agent_coordination", "system_vitality",
                       # "memory_coherence", "formal_time", "layer_sync"
    deterministic: bool  # contrato declarado: ¿es puro?
    is_observer: bool    # True si es read-only (kronos, symbiosis pulse)

    def tick(self, ctx: "TickContext") -> "TickResult": ...
    def current_phase(self) -> Optional[str]: ...
    def supports_dry_run(self) -> bool: ...
```

**Decisiones de diseño**:
- `dimension` es un string libre (no enum cerrado) para no obligar a una taxonomía rígida ahora.
- `is_observer=True` para `kronos` y similares: el scheduler puede tratarlos diferenciado (no contar como mutación).
- `current_phase()` puede devolver `None` para ticks sin fase explícita (`wallet`, `modules/heartbeat`).
- `supports_dry_run()` permite migración gradual: un tick puede entrar al protocolo sin soportar dry-run desde día 1, pero queda explícito.

---

## 4. `TickContext`

```python
@dataclass(frozen=True)
class TickContext:
    """Contexto inmutable que el scheduler pasa a cada TickSource."""

    tick_id: str               # UUIDv4 único por invocación (no por source)
    timestamp: datetime        # ISO UTC, generado por el scheduler
    source: str                # nombre del TickSource invocado
    phase: Optional[str]       # fase global del scheduler, si existe
    energy_budget: Optional[float] = None
                               # presupuesto opcional (vortex, nexus lo usan)
    correlation_id: Optional[str] = None
                               # agrupa ticks de un mismo evento upstream
    dry_run: bool = False      # si True: NO mutar estado, sólo simular
    inputs: Dict[str, Any] = field(default_factory=dict)
                               # parámetros específicos del source
                               # (compassion_factor, memory_usage, etc.)
```

**Por qué frozen**: `TickContext` viaja entre capas. Hacerlo inmutable evita que un tick mutue el contexto y contamine al siguiente.

**Por qué `inputs: Dict`**: cada tick tiene parámetros distintos (`nexus.compassion_factor`, `trinity.fear_signal`, `crystal.ticks`). El protocolo no debe forzar un shape común — el TickSource sabe leer sus propios inputs.

---

## 5. `TickResult`

```python
@dataclass(frozen=True)
class TickResult:
    """Resultado canónico devuelto por todo TickSource."""

    source: str                       # nombre del TickSource
    phase_before: Optional[str]       # fase ANTES del tick
    phase_after: Optional[str]        # fase DESPUÉS del tick
    state_delta: Dict[str, Any]       # SOLO los campos que cambiaron
                                       # (no estado completo — eso es get_status)
    events: List[Dict[str, Any]] = field(default_factory=list)
                                       # eventos generados (CrystalEvent, etc.)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    duration_ms: float = 0.0
    deterministic: bool = False        # si esta invocación FUE determinista
                                       # (puede diferir del source.deterministic
                                       # si dry_run inyectó randomness controlada)

    # Trazabilidad
    tick_id: str = ""                  # eco del TickContext.tick_id
    correlation_id: Optional[str] = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # Side-effects DECLARADOS (invariante #2 de §6)
    side_effects: List[str] = field(default_factory=list)
                                       # ej. ["wrote: time_crystal_vault",
                                       #      "emitted: socket.crystal_event",
                                       #      "persisted: ssb.credits"]

    # Métricas de la dimensión propia (preserva semántica)
    measurement: Dict[str, float] = field(default_factory=dict)
                                       # ej. wallet: {"pulse_delta": 0.23,
                                       #              "klein_spillover": 0.0}
                                       # ej. crystal: {"harmonic_hz": 432.0,
                                       #               "resonance_count": 2}
```

**Por qué `state_delta` y no `state`**: el delta es auditable y comprimible. Estado completo se obtiene con `get_status()` aparte.

**Por qué `measurement` separado**: aquí vive la **semántica económica-relacional propia** de cada tick (la dimensión que mide). UnifiedTick NO la aplasta — la nombra explícitamente.

**Limitación reconocida del shape `Dict[str, float]`**: dimensiones puramente escalares se acomodan bien (`pulse_delta`, `harmonic_hz`, `sync_factor`). Dimensiones relacionales o estructurales (ej. el grafo de flujos del `vortex`, la lista de esferas tras división Banach-Tarski en `trinity-fuga`) NO caben aquí — esas estructuras pertenecen al `state_delta` o `events`. Si esto resulta insuficiente en C1, considerar relajar a `Dict[str, Any]` o introducir `measurement_structured: Dict[str, Any]` aparte. **Decidir en C1, no antes.**

---

## 6. Invariantes — los 6 del usuario + 3 derivados

### Los 6 declarados

1. **Independencia entre ticks**: un tick NO debe depender de otro tick implícito.  
   *Hoy violado por*: `heartbeat` invoca 9 sub-pulsos (incluye `nexus._pulse_*`). En C1 estos sub-pulsos deben ser ticks declarados o renombrados a `_substep_*`.

2. **Side-effects declarados**: todo efecto secundario debe figurar en `TickResult.side_effects`.  
   *Hoy violado por*: ninguno declara nada. Todos son cajas negras.

3. **`dry_run` obligatorio**: todo tick debe poder correr en `dry_run=True` sin mutar.  
   *Hoy violado por*: ninguno lo soporta.

4. **Observable**: todo tick debe devolver `TickResult` rastreado con `tick_id`.  
   *Hoy violado por*: respuestas son shapes ad-hoc, sin `tick_id`.

5. **Cero singletons silenciosos**: ningún tick debe crear nueva instancia global silenciosa.  
   *Hoy violado por*: `VORTEX = VortexOrchestrator()` top-level en `ssb_hermes_orchestrator.py:379`.

6. **Orden explícito**: el orden de ticks debe ser explícito (no acoplado a orden de import).  
   *Hoy violado por*: `heartbeat` define el orden de sus 9 sub-pulsos hardcodeado en código; otro orden requeriría editar el método.

### 3 invariantes adicionales derivados de la crítica del usuario

7. **Preservación de dimensión** (NUEVO): cada `TickSource` declara su `dimension` y la mantiene observable en `TickResult.measurement`. Unificar interfaz NO autoriza a aplastar la semántica económico-relacional.

8. **Distinción mutador / observador** (NUEVO, formalizado en C1.1-C-1.5): `is_observer=True` para fuentes que sólo leen. El scheduler no debe contarlas como ticks de mutación. **Hoy ningún tick listado en §1 califica como observador puro** — incluso `kronos`, que parece lectura por ser `GET`, muta. Este invariante existe para futuras fuentes (ej. `symbiosis/pulse` si se confirma read-only) y para forzar honestidad en el flag.

   **Invariante formal (cierre de decisión §C1.1-C-A):**

   ```
   is_observer=True  ⇒  state_delta == {} ∧ side_effects == []
   ```

   Reglas derivadas:

   - **Si `is_observer=True`** (lectura pura):
     - NO muta estado del sistema envuelto ni de sus dependencias.
     - NO declara `side_effects` (`side_effects == []` obligatorio).
     - Devuelve `state_delta == {}` obligatorio.
     - **Puede** devolver `measurement` (telemetría observada).
     - **Puede** devolver `events` SOLO si son reportes derivados de la lectura
       (ej. `PHASE_REPORT`), NO actos del sistema (NO `WROTE_*`, NO
       `EMITTED_*`, NO `TRIGGERED_*`).
     - `phase_before` y `phase_after` pueden ser iguales o distintas; lo
       importante es que la diferencia, si existe, NO sea consecuencia del
       acto de leer (ej. fase del sistema cambió entre dos lecturas
       independientes).

   - **Si `is_observer=False`** (mutador o potencial mutador):
     - **Puede** mutar o no mutar.
     - **Si muta**, `side_effects` debe declarar las mutaciones con verbos
       canónicos (§10).
     - **Si NO muta** en una invocación concreta (ej. early return, validación
       falla, sistema en estado terminal), debe explicar la ausencia de
       mutación vía `warning` o vía `measurement` (no silenciar — el
       consumer debe poder distinguir "no muté porque era observer" de
       "no muté porque algo falló").

   **`kronos` queda como caso ejemplar** (test de regresión vivo):
   - Endpoint `GET /api/kronos/tick` aparenta ser observer.
   - `KronoSync.get_state()` llama internamente `tick()` y muta
     `tick_count`, `phi_pulse`, `phase`, `last_tick`, `statistics{...}`.
   - Por tanto `KronosTickAdapter.is_observer = False` es **correcto y
     obligatorio**. Mentir (declarar `is_observer=True`) violaría esta
     invariante y rompería los tests.

   **Notas sobre `measurement` y `status_after` (cierre de hallazgos del
   code review C1.1-C-1):**

   - `measurement` es **telemetría observable**. NO es fuente canónica
     de control. Si C2 (scheduler) o C3 (orchestrator) quieren usar
     `measurement` para decisiones (gating, routing, validaciones),
     deberán introducir validación/canonicalization explícita en esa
     capa, no asumir tipos ni rangos del adapter. El Protocol garantiza
     `Dict[str, float]`, nada más.
   - **`status_after`** dentro de `state_delta`: tolerado en C1.x cuando
     un campo SOLO es derivable después de mutar (no hay `before` honesto
     sin mutar el sistema). Caso paradigmático: `KronosTickAdapter`
     donde `sync_factor`/`quality`/`time_dilation`/`optimal_for_exchange`
     solo existen después de `get_state()`. En C2 (anexo Protocol),
     considerar renombrar a `derived_status_after` como nombre estable
     y formalizar como key reservada del shape de `state_delta`.

   **Tests que enforzan esta invariante**: `tests/test_observer_invariant.py`
   (paso C1.1-C-1.5, **10 tests**). Cubre: dummy observer cumple
   (state_delta vacío, side_effects vacíos, measurement permitido,
   PHASE_REPORT permitido, helper detecta violación de un LiarObserver
   con AssertionError), dummy mutator también cumple su variante
   (puede declarar state_delta y side_effects sin restricción), y
   regresión viva: `KronosTickAdapter.is_observer is False` queda
   capturado como propiedad observable.

9. **Determinismo declarado**: el flag `deterministic` es contractual. Si un tick se declara determinista pero introduce `time.time()` o `random` en hot path, es bug y rompe el invariante.

---

## 7. Plan de migración — C1 → C4

### C1 — Adapters sin tocar endpoints (próxima sesión candidata)
- ~~Crear `aeth3r_core/tick/protocol.py` con `TickSource`, `TickContext`, `TickResult`.~~ **HECHO en C1.0 (sesión 2026-05-07)**: ver `aeth3r_core/tick/protocol.py` + `tests/test_tick_protocol.py` (20 tests, 5 grupos: imports, TickContext frozen, TickResult frozen, TickSource runtime_checkable, invariantes spec §6). Decisión tomada en C1.0 sobre `measurement: Dict[str, float]` → escalar (estructuras complejas van a `state_delta`/`events`). Suite 262/262 OK.
- **C1.1-A HECHO (sesión 2026-05-07)**: adapters deterministas puros `WalletTickAdapter` (`internal_value`) y `CrystalTickAdapter` (`harmonic_resonance`) en `aeth3r_core/tick/adapters/`. 24 tests en `tests/test_tick_adapters_deterministic.py`. Suite 286/286 OK. Decisión C1.1-A sobre dry_run: ambos devuelven `warnings=["dry_run_not_supported_yet"]` sin mutar (no se finge simulación; honestidad explícita). Cero cambios en `fractal_wallet.py`, `time_crystal.py` ni endpoints.

  **Divergencia semántica documentada (CrystalTickAdapter ↔ endpoint legacy `POST /api/crystal/tick` en `app.py:3195`)**: el adapter clampea `inputs["ticks"]` al rango `[1, 100]` y normaliza inputs no-int (string, None) a `1`; el endpoint legacy aplica solo `min(ticks, 100)` sin clamp inferior ni normalización robusta de tipos. C1.1-A prioriza el contrato UnifiedTick (defensivo y explícito) sobre la fidelidad al comportamiento legacy. **C2 debe alinear el endpoint con la normalización del adapter** (no al revés) para eliminar el drift.

  **Convención de `side_effects` adoptada en C1.1-A** (estabilizar antes de C1.1-B/C para auditoría uniforme):
  - Formato: `"<verbo>: <namespace>.<recurso>"`.
  - Verbos canónicos: `mutated`, `appended`, `triggered`, `emitted`, `persisted`, `read`, `redistributed`, `invoked`.
  - Ejemplos en C1.1-A: `"mutated: wallet.balance"`, `"triggered: klein_spillover"`, `"mutated: crystal.tick_count"`, `"appended: crystal_log"`, `"triggered: _crystallize_epoch"`.
  - **`redistributed` (añadido en C1.1-B paso 2)**: usar cuando un tick redistribuye una cantidad conservada entre N receptores sin crear ni destruir el total transferido (suma 0 sobre el subsistema). Ejemplo: `"redistributed: nexus.energy_reserves"`. Distinto de `mutated` (cambio puntual) y `emitted` (creación). Si la redistribución no preserva la suma (porque hay generación nueva en el mismo tick), declarar AMBOS: `mutated: nexus.organs` + `redistributed: nexus.energy_reserves`.
  - **`invoked` (añadido en C1.1-B paso 3)**: usar cuando un meta-tick invoca sub-pulsos de otros órganos en cascada (no se conoce el detalle exacto de side_effects de cada sub-pulso desde el adapter, pero se declara la cascada de invocación como side_effect explícito). Ejemplo: `"invoked: heartbeat.sub_pulses"`. NO sustituye a `mutated`/`appended` del propio adapter (esos siguen siendo necesarios para los recursos LOCALES). Es marcador de "delego control a otros adapters/órganos". **Guideline para C1.1-C**: usar `invoked` SOLO si `meta_tick=True` y el adapter realmente delega control a >2 sub-pulsos heterogéneos. Si solo llama a 1-2 helpers internos, usar `triggered: <namespace>.<helper>` por nombre. Esto distingue meta-ticks reales (heartbeat) de adapters con composición menor.

  **Convención de `phase_before` / `phase_after`** (refinada en C1.1-B paso 3 tras code review): ambos campos DEBEN estar en el mismo dominio para que la transición sea auditable. Si el sistema interno reporta la fase en formato distinto (e.g. heartbeat tiene `phase` enum `ORDEN/TRANSICION/CAOS` pero el clock subyacente tiene `clock_phase` numérico), el adapter elige UN dominio para `phase_before/after` y exporta el otro dominio como `event` explícito (type `PHASE_REPORT`). Heartbeat usa proxy nexus (`clock_phase=...`) en ambos lados y emite `{type: PHASE_REPORT, phase_enum: ORDEN, tick: N}` como evento.
  - C1.1-B/C deben seguir esta convención. Cualquier nuevo verbo se documenta acá antes de usarse.
- **C1.1-B paso 1 HECHO (sesión 2026-05-07)**: `VortexTickAdapter` (`agent_coordination`, `deterministic=False`) en `aeth3r_core/tick/adapters/vortex.py`. 16 tests en `tests/test_tick_adapters_vortex.py`. Suite 302/302 OK. Plantilla para ticks no deterministas con fase enum: `phase_before/phase_after` ∈ {`ORDEN`, `TRANSICION`, `CAOS`}; `actions` del orquestador serializadas a `events`; resolución lazy del singleton `VORTEX` para no romper hygiene de imports. Decisión: `deterministic=False` es honesto porque `_create_value_flow()` y `generate_sovereignty_credit()` usan `hashlib.sha256(time.time())`. Cero cambios en `server/ssb_hermes_orchestrator.py` ni endpoint `/api/vortex/advance`.
- **C1.1-B paso 2 HECHO (sesión 2026-05-07)**: `NexusTickAdapter` (`layer_synchrony`, `deterministic=False`) en `aeth3r_core/tick/adapters/nexus.py`. 24 tests en `tests/test_tick_adapters_nexus.py`. Suite 327/327 OK. **Primer adapter donde Física ↔ Economía ↔ Salud queda explícita en `measurement`**: `energy_generated` (Física), `total_energy_delta`/`crystals_created` (Economía), `health_proxy=avg(resonance_factor)` (proxy de resonancia/activación relacional, NO salud clínica — `resonance_factor` crece monótonamente por diseño de `QuantumOrgan.receive_compassionate_energy`, así que el proxy es un índice acumulativo de sintonía inter-órgano, no una métrica con caída posible; semántica explícita para evitar lecturas erróneas en C2/C3). Valida `compassion_factor` con clamp `[0.0, 1.0]` + warning si fuera de rango (endpoint legacy `/api/nexus-temporal/tick` NO clampea — divergencia documentada igual que en C1.1-A para crystal). Diff por órgano en `state_delta.organs.<id>` con before/after de energy_reserve/phase/resonance. TimeCrystal del orchestrator serializado en `events` con type `TIME_CRYSTAL_CREATED`. `side_effects` declara verbo nuevo `redistributed` (canonizado en §10). Cero cambios en `server/nexus_temporal.py` ni endpoint.
- **C1.1-B paso 3 HECHO (sesión 2026-05-07)**: `HeartbeatTickAdapter` (`system_vitality`, `deterministic=False`, `meta_tick=True`) en `aeth3r_core/tick/adapters/heartbeat.py`. 20 tests en `tests/test_tick_adapters_heartbeat.py`. **Primer META-TICK del sistema**: envuelve `MasterIntegration.execute_heartbeat()` que pulsa 10 sub-órganos en cascada (`_pulse_nexus_temporal`, `_pulse_quantum_observer`, `_pulse_anomaly_detector`, `_pulse_ontological_core`, `_pulse_hardware_explorer`, `_pulse_hermes_engine`, `_pulse_hermes_financial`, `_pulse_ssb_orchestrator`, `_pulse_self_network`, `_pulse_genesis_lm`). `meta_tick=True` declarado como atributo del adapter (extensión informal del Protocol; cuando C2 formalice `TickSource.meta_tick`, este atributo se vuelve oficial sin cambios). `measurement` (9 claves): `heartbeat_count`, `total_energy_consumed/value_generated` + deltas del tick, `organs_count`, `healthy_organs_count` (umbral 0.5), `anomalies_found_count`, `active_flows_count`. `state_delta` incluye `heartbeat_count`, `total_energy_consumed`, `total_value_generated`, `flow_history_count`, `active_flows_count`, y `organ_health` con diff por órgano O `organ_health_status_after` como fallback explícito si no cambió (cumple regla spec §6). `events`: `ANOMALY_DETECTED` + `VALUE_FLOW` serializables. `side_effects` incluye verbo nuevo `invoked: heartbeat.sub_pulses` (canonizado en §10). NO es scheduler. NO crea scheduler. Cero cambios en `server/master_integration.py` ni endpoint `/api/master-integration/heartbeat`. Cierra el subgrupo B; abre subgrupo C (anomalías).
### C1.1-B — Cierre forense del subgrupo (adapters complejos con fase)

**Sesión 2026-05-07. Subgrupo B cerrado tras paso 3.** Esta subsección consolida el subgrupo en una vista unificada para auditoría sin tener que reconstruir desde los HECHO individuales.

#### Adapters entregados

**`VortexTickAdapter`** (`aeth3r_core/tick/adapters/vortex.py`)
- dimensión: `agent_coordination`
- `deterministic=False` (uso de `hashlib.sha256(time.time())` en `_create_value_flow` / `generate_sovereignty_credit`)
- fase explícita enum: `phase_before/phase_after` ∈ {`ORDEN`, `TRANSICION`, `CAOS`}
- singleton `VORTEX` aislado con snapshot/restore en tests
- NO toca endpoint `/api/vortex/advance`
- NO modifica `server/ssb_hermes_orchestrator.py`

**`NexusTickAdapter`** (`aeth3r_core/tick/adapters/nexus.py`)
- dimensión: `layer_synchrony`
- `deterministic=False`
- explicita Física ↔ Economía ↔ Salud en `measurement` (`energy_generated` / `total_energy_delta` + `crystals_created` / `health_proxy`)
- `health_proxy = avg(resonance_factor)` es **resonancia acumulativa, NO salud clínica** (monótona creciente por diseño de `QuantumOrgan.receive_compassionate_energy`)
- valida `compassion_factor` con clamp `[0.0, 1.0]` + warning (divergencia documentada con endpoint legacy)
- NO toca endpoint `/api/nexus-temporal/tick`
- NO modifica `server/nexus_temporal.py`

**`HeartbeatTickAdapter`** (`aeth3r_core/tick/adapters/heartbeat.py`)
- dimensión: `system_vitality`
- `meta_tick=True` (atributo informal del adapter; se formaliza en C2)
- `deterministic=False`
- pulsa **10 órganos** efectivamente (`_pulse_nexus_temporal` ... `_pulse_genesis_lm`), pero el **inventario canónico de salud = 12 órganos** del enum `SystemOrgan` (incluye `LIVING_LANGUAGE` y `OMEGA_VORTEX` declarados en `organ_health` pero no pulsados); `measurement` expone ambos: `organs_count=12` y `pulsed_organs_count=10`
- `phase_before` y `phase_after` en **mismo dominio** (proxy nexus `clock_phase=...`)
- la fase enum `ORDEN/TRANSICION/CAOS` viaja como **event separado tipo `PHASE_REPORT`**
- NO toca endpoint `/api/master-integration/heartbeat`
- NO modifica `server/master_integration.py`

#### Invariantes estabilizadas durante el subgrupo B

Cada uno de estos puntos pasó de "decisión ad-hoc en un paso" a "regla del subgrupo" tras los code reviews de los pasos 1, 2 y 3:

1. **Lazy resolve de singletons** — los adapters NO importan singletons en module-load; los resuelven dentro de `tick()` para preservar import hygiene (verificable con test `test_no_heavy_modules_pulled_by_adapter_module`).
2. **Injection opcional para tests** — todos los adapters aceptan la dependencia inyectada en `__init__` (orchestrator/nexus/master) y caen al singleton si es `None`. Permite tests aislados y producción sin cambios.
3. **Snapshot/restore obligatorio para singletons** — `setUp/tearDown` deben capturar y restaurar el estado mutable del singleton tocado. Sin esto, los tests del subgrupo B contaminan el resto de la suite (348 tests).
4. **`dry_run_not_supported_yet` no muta** — los tres adapters declaran `supports_dry_run() = False` y, en modo `dry_run`, devuelven warning explícito + `state_delta={}` + `side_effects=[]`, sin invocar el método mutador subyacente. Honesto vs fingir éxito.
5. **`side_effects` con verbos canónicos** (ver §10): `mutated`, `appended`, `triggered`, `emitted`, `persisted`, `read`, `redistributed` (paso 2), `invoked` (paso 3). Cualquier nuevo verbo se documenta antes de usarse.
6. **`measurement` preserva semántica, no solo números** — cada clave numérica viene con justificación documentada (qué dimensión mide y por qué). Ejemplos: `health_proxy` ≠ salud clínica; `pulsed_organs_count` ≠ `organs_count`.
7. **`phase_before/after` deben estar en el mismo dominio** — refinado en paso 3. Si el sistema interno reporta fase en formato distinto al adapter, el adapter elige UN dominio y exporta el otro como `event` explícito.
8. **`meta_tick=True`** cuando un tick pulsa sub-sistemas heterogéneos (>2). Para 1-2 helpers internos NO se usa `meta_tick`, se usa `triggered: <namespace>.<helper>` por nombre.

#### Estado de tests al cierre

- Suite global: **348/348 OK**.
- Conteo por adapter del subgrupo B:
  - `vortex`: **17** tests (`tests/test_tick_adapters_vortex.py`)
  - `nexus`: **24** tests (`tests/test_tick_adapters_nexus.py`)
  - `heartbeat`: **21** tests (`tests/test_tick_adapters_heartbeat.py`)

#### Siguiente bloque: C1.1-C — anomalías

NO empezado. Targets:
- `kronos` (anomalía REST: `GET /api/kronos/tick` muta — ver §1.1)
- `trinity-fuga` (shape anidado: `modules.banach.{saturation,phase,division_triggered}`)
- `reloj`
- satélites:
  - `modules/heartbeat`
  - `omega/heartbeat`
  - `self-network/tick`
  - `symbiosis/pulse` (si aplica tras inventario)
- **Cero cambios** en endpoints existentes. Cero cambios en lógica de negocio.
- Tests de contrato validan que cada adapter respeta el `TickSource` Protocol.

### C1.1-C — Pre-arquitectura de anomalías: observer, reloj, bifurcación

**Sesión 2026-05-07 (spec-only). Cero código.** Esta subsección se escribe ANTES de implementar el primer adapter de C1.1-C porque el subgrupo C va a forzar 3 decisiones arquitectónicas que NO se forzaron en A ni en B. Documentarlas acá evita re-documentar al revés cuando aparezcan en mitad de un paso.

**Orden propuesto del subgrupo C:** kronos → reloj → trinity-fuga → satélites. Justificación: kronos formaliza observer-vs-mutator; reloj formaliza reloj-como-proyección; trinity-fuga formaliza bifurcación; satélites son derivaciones periféricas que probablemente revelen un mixin común al final.

#### A. Observer vs Mutator real

- **`is_observer=True` significa: el tick NO muta ningún estado del sistema envuelto NI de sus dependencias.** Es lectura pura. `state_delta = {}` y `side_effects = []` son obligatorios cuando `is_observer=True`.
- **`kronos` actualmente parece lectura por ser `GET`, pero muta internamente** (`Kr0noSync.get_state()` llama `self.tick()` que muta contadores y fase — anomalía documentada en §1.1).
- **Decisión para el adapter de Kronos**: NO marcarlo `is_observer=True` mientras envuelva `Kr0noSync.get_state()`. Sería mentira. El adapter debe declarar `is_observer=False` y `side_effects=["mutated: kronos.tick_count", "mutated: kronos.phase"]` exponiendo la anomalía honestamente.
- **Opción futura (C2 o más allá)**: separar dos adapters distintos:
  - `KronosPhaseObserver` (`is_observer=True`, lectura read-only de la fase actual sin mutar — requiere o bien un método `peek()` nuevo en `Kr0noSync` o bien snapshot/restore defensivo).
  - `KronosTickMutator` (`is_observer=False`, hace avanzar el reloj explícitamente).
- **Consecuencia en el Protocol**: añadir invariante en §6 — *"si `is_observer=True`, entonces `state_delta={}` y `side_effects=[]`"*. NO se hace en esta sesión (es cambio al Protocol). Se anota como pendiente.

#### B. Reloj como proyección, no master

- **`reloj` y `kronos` no son el fundamento del UnifiedTick.** Por §0, el contrato modela transición, no tiempo. El reloj es UNA fuente de fase entre otras.
- Son **proyecciones temporales de la transición**: convierten una transición observable en una etiqueta de fase comparable (`clock_phase=...`, `tick_count=N`, `phase_enum=ORDEN`).
- **El scheduler futuro (C3) PUEDE usar reloj/kronos como heurística de orden** (ej. "ejecutá los ticks en orden de tick_id creciente del reloj"), pero NO debe depender ontológicamente de ellos. Si el scheduler dejara de tener acceso al reloj, debería seguir funcionando con orden de llegada o con cualquier otra fase comparable.
- **Consecuencia para los adapters de reloj/kronos**: van a ser CHICOS. `measurement` puede tener literalmente 1-2 claves (`tick_count`, `phase_index`). `state_delta` puede ser `{}` honesto si el adapter es `is_observer=True`. Bien — eso es lo que un reloj es: poco contenido, mucha presencia.
- **Pregunta pendiente**: ¿`reloj` y `kronos` deben compartir dimensión (`temporal_phase`) o tener cada uno la suya (`relojin_phase`, `kronos_phase`)? Si miden lo mismo, una sola dimensión permite agregación. Si miden tiempos formales DISTINTOS (uno indefinido/lazy, otro discreto/incremental), separar es honesto. Decisión se toma en el paso correspondiente, no acá.

#### C. Bifurcación / branches (`trinity-fuga`)

- **`trinity-fuga` no es transición lineal simple.** El sistema envuelto (`process_tick` con módulos `groky/banach/dirac/shadow`) puede producir bifurcación, división de saturación (`division_triggered`), múltiples esferas/rutas paralelas. Es un tick fractal, no un tick puntual.
- **`TickResult` actual asume 1→1**: solo tiene un `state_delta`, una `phase_after`, un `measurement`. NO tiene forma de representar "este tick generó 3 ramas que evolucionan distinto".
- **Decisión pendiente — registrar opciones, NO elegir todavía:**

  | Opción | Cómo se ve | Pro | Contra |
  |--------|------------|-----|--------|
  | **1. Campo opcional `branches: List[TickResult]`** | `TickResult` recursivo. Bifurcación = N sub-resultados anidados. | Estructura preservada, recursivo, audita rama por rama. | Cambia el Protocol (campo nuevo). Serialización más compleja. Riesgo de profundidad infinita. |
  | **2. Campo opcional `branch_events: List[Dict]`** | `TickResult` plano + nuevo canal específico para describir ramas como datos, no como sub-resultados. | Cambio mínimo al Protocol (un campo opcional `[]` por defecto). Compatible hacia atrás. | Cada rama queda como dict ad-hoc, no como `TickResult` validable. Pierde validación uniforme. |
  | **3. Mantener bifurcaciones como `events`** | `TickResult` no cambia. Cada rama va como `event` con `type=BRANCH_FORK`. | Cero cambios al Protocol. | Pérdida estructural fuerte: las ramas son datos sin schema, no auditables uniformemente. trinity-fuga se vuelve "evento opaco". |
  | **4. Crear `BifurcatingTickResult` separado** | Subclase / dataclass paralela del `TickResult`. Adapters bifurcantes devuelven el subtipo. | Aísla el cambio a los ticks que realmente bifurcan. | Rompe la uniformidad de `TickSource.tick() -> TickResult`. Consumidores tienen que `isinstance`. Mayor complejidad de tipos. |

- **Tradeoffs adicionales**:
  - Opciones 1 y 2 requieren tocar `aeth3r_core/tick/protocol.py` (cambio al Protocol → afecta a TODOS los adapters existentes, aunque sea retrocompatible).
  - Opción 3 NO toca nada pero acepta deuda semántica explícita.
  - Opción 4 fragmenta el tipo de retorno (consumidores se complican).
- **Recomendación tentativa (no vinculante hasta el paso de implementación)**: opción 2 es la de menor disrupción y mayor honestidad estructural. Opción 1 sería más pura pero abre la puerta a recursión que no está justificada por el sistema actual (trinity-fuga bifurca pero no anida bifurcaciones de bifurcaciones, hasta donde sabemos).
- **Decisión se difiere al paso C1.1-C-3** (cuando se vaya a implementar trinity-fuga, no antes). Por ahora solo registramos las 4 opciones para que el paso 3 no empiece desde cero.

#### Restricciones explícitas para esta sesión spec-only

- NO implementar `KronosTickAdapter` todavía.
- NO implementar `RelojTickAdapter` todavía.
- NO implementar `TrinityFugaTickAdapter` todavía.
- NO tocar `aeth3r_core/tick/protocol.py` todavía.
- NO modificar tests.
- Solo documentación. Cero código funcional.

#### Tracking de las 3 decisiones (para el paso correspondiente)

| Decisión | Forzada por | Bloquea | Sesión donde se cierra |
|----------|-------------|---------|------------------------|
| Observer vs mutator real (invariante en §6) | kronos | C1.1-C-1 (kronos adapter) | **PARCIALMENTE CERRADA en C1.1-C-1**: el adapter de Kronos quedó como mutator declarado (`is_observer=False`); la invariante formal en §6 (`is_observer=True ⇒ state_delta={} ∧ side_effects=[]`) NO se añadió al Protocol todavía (sigue pendiente para anexo previo a C2). |
| Reloj como proyección (dimensión: una o múltiples) | reloj | C1.1-C-2 (reloj adapter) | C1.1-C-2 |
| Bifurcación: opción 1/2/3/4 | trinity-fuga | C1.1-C-3 (trinity-fuga adapter) | C1.1-C-3 (con posible anexo Protocol previo si gana 1 o 2) |

#### C1.1-C-4B HECHO (sesión 2026-05-07) — `SymbiosisPulseTickAdapter`

**Segunda anomalía REST GET-mutador del sistema** (después de `GET /api/kronos/tick`). El endpoint `GET /api/symbiosis/pulse` parece lectura biométrica pero invoca `UniversalGrammar.read_pulse()`, que muta `pulse_history` (append + trim a 60) y además dispara internamente `symbiosis.sentir_cuerpo()` → `_record_state` que muta `symbiosis.state_history` y reemplaza `symbiosis.last_state`. Cadena de mutación encadenada de profundidad 2.

**Auditoría previa (paso 0 obligatorio):**

| Aspecto | Hallazgo |
|---------|----------|
| Endpoint | `GET /api/symbiosis/pulse` (`app.py:4760`) — anomalía REST: GET que muta |
| Función real | `UniversalGrammar.read_pulse()` (`aeth3r_core/L0_physical/hardware_symbiosis.py:281`) |
| Mutaciones directas | `grammar.pulse_history.append(time.time())` + trim a 60 |
| Mutaciones encadenadas | `grammar.symbiosis.sentir_cuerpo()` → `_record_state` muta `symbiosis.state_history` (append + trim a 100) y `symbiosis.last_state` (reasignación) |
| Determinismo | NO — `_phantom_sensing` usa `random.uniform`; `BiometricState.timestamp = time.time()` |
| Fase derivable | `rhythm` ∈ {`regular`, `irregular`} desde `state.calculate_stress() < 0.5` (lógica espejo del módulo, líneas 286-291) |
| Read-only verificable | parcialmente — `last_state.calculate_stress()` es lectura pura; permite derivar phase pre-tick sin tocar nada |

**Decisiones del adapter** (`aeth3r_core/tick/adapters/symbiosis.py`, 15 tests en `tests/test_tick_adapters_symbiosis.py`):

- `name="symbiosis_pulse"`, `dimension="symbiotic_signal"` (único en el sistema — biométrico L0), `deterministic=False`, **`is_observer=False`** (denuncia honesta de la cadena de mutación encadenada).
- `phase_before/after` en mismo dominio (`None | "regular" | "irregular"`). `phase_before` derivado de `last_state` PRE-tick (lectura pura vía `state.calculate_stress()`, no llama `read_pulse`). Si `last_state is None` (boot), `phase_before=None`. `phase_after` derivado del `last_state` post-tick.
- `measurement` con 5 claves reales (todas float): `bpm`, `strength`, `resonance`, `pulse_history_count`, `rhythm_irregular` (0/1 derivado del payload — NO inventar).
- `state_delta` con diff condicional: `pulse_history_count_before/after` + `last_pulse_timestamp_after` (status_after-style explícito por spec §6) + `rhythm_before/after` + `symbiosis_state_history_count_before/after` + `symbiosis_last_state_replaced=True` cuando aplica.
- `events`: `PULSE_READ` (hecho observado, distinto de `MODULES_HEARTBEAT_EMITTED` del C-4A que era acto en bus externo) con payload `{bpm, strength, rhythm, resonance}`. `PHASE_REPORT` solo cuando `phase_after != phase_before` y `phase_after is not None`.
- `side_effects` derivados del DIFF observado, no de la suposición (mismo principio forense del C-4A): `appended: grammar.pulse_history` cuando count crece; cuando ya estaba en 60 (límite), `appended` + `mutated: grammar.pulse_history` (declara trim activo); `appended: symbiosis.state_history` y `mutated: symbiosis.last_state` cuando los respectivos snapshots difieren.
- `dry_run` honesto: warning `dry_run_not_supported_yet`, `state_delta={}`, `side_effects=[]`, NO llama `read_pulse` ni `sentir_cuerpo`. measurement parcial con `pulse_history_count` (lectura pura del snapshot pre-tick). `phase_before == phase_after` (sin tick, no cambia).
- `current_phase()` read-only puro: lee `last_state.calculate_stress()` sin llamar `read_pulse`. Test viva: `test_current_phase_does_not_mutate`.
- Verbo `read:` NO añadido al spec — `sentir_cuerpo` muta, así que se declara como `appended/mutated`, no como observación. Si en C2 algún adapter requiere expresar lectura pura tracable, considerar canonizar `read:` entonces.
- Verbo `pulled:` NO añadido — `read_pulse` no extrae de cola. La semántica correcta es la cadena `appended` + `mutated`.

**Garantías arquitectónicas (tests vivos):**

- `test_get_mutator_denounced`: `is_observer=False` Y `appended: grammar.pulse_history` aparece tras tick real. La denuncia se respalda con efecto observable.
- `test_dry_run_does_not_mutate`: invariantes vivas sobre `pulse_history`, `state_history` y `last_state` (instancia preservada).
- `test_side_effects_trim_when_history_at_max`: cuando count llega al límite, ambos verbos (`appended` + `mutated`) se declaran. Trim activo no se silencia.
- `test_phase_before_none_if_no_prior_state`: contrato del dominio de fase respetado en boot.

**Snapshot/restore en tests:** `_GrammarSnapshot` captura `pulse_history`, `intent_buffer`, `symbiosis.state_history`, `symbiosis.last_state` y los restaura en `tearDown`. Aislamiento total entre tests.

**Patrón canonizado (mismo principio del hardening C-4A):** "verificar el efecto observado, no asumir el efecto declarado". El adapter compara snapshot pre/post `read_pulse()` y solo declara los efectos que el diff confirma.

**Hardening forense post code review (FAIL acotado cerrado):** el code review detectó que en saturación (`pre_count == 60` para `pulse_history`, `pre_count == 100` para `state_history`), la heurística de capacidad declaraba `appended + mutated` por la simple regla "count==max → trim activo", sin verificar evidencia. Si `read_pulse` fallaba silenciosamente en estado saturado, el adapter generaba falso positivo forense. **Solución:** cruzar el diff de count con evidencia secundaria.

| Bus | Saturación | Evidencia secundaria | Si no hay evidencia |
|-----|-----------|---------------------|--------------------|
| `grammar.pulse_history` (cap 60) | `pre==60` | `last_pulse_timestamp` cambió | NO declarar side_effects + warning `symbiosis_pulse_history_unchanged` |
| `symbiosis.state_history` (cap 100) | `pre==100` | `id(state_history[-1])` cambió | NO declarar side_effects (warning ya cubierto por pulse_history en el caso síncrono) |

El warning `symbiosis_pulse_history_unchanged` ahora cubre AMBAS ramas: sub-saturación (`count == pre_count` con `pre_count < 60`) y saturación (`pre_count >= 60` con `last_pulse_timestamp == pre_ts`). Tests de regresión añadidos: `test_silent_failure_at_pulse_history_saturation_no_false_positive`, `test_real_tick_at_saturation_declares_append_and_mutated`, `test_state_history_saturated_uses_last_id` (3 tests, total 18 en el archivo).

**Generalización para C2:** "evidencia secundaria con id() o timestamp del último elemento" debe ser el patrón estándar para cualquier adapter que envuelva una colección con trim/cap. El simple diff de count miente en saturación.

NO modificado `aeth3r_core/L0_physical/hardware_symbiosis.py`. NO modificado endpoint `GET /api/symbiosis/pulse`. NO modificado Protocol.

#### C1.1-C-4D HECHO (sesión 2026-05-07) — `SelfNetworkTickAdapter` — **CIERRE SUBGRUPO C-4**

**Último adapter del subgrupo C-4 (satélites).** Envuelve `SELFNetwork.tick()` (`server/self_network_live.py:538`), expuesto en `server/blueprints/modules_bp.py:231` como `POST /api/self-network/tick`. Adapter sobre red de pares con persistencia DB cada 10 ticks.

Declaraciones:
- `name = "self_network"`, `dimension = "self_protocol_progress"`
- `deterministic = False` — 4 fuentes de `random.uniform` (energy, resonance, trust ajustes)
- `is_observer = False` — muta `_tick_counter`, `peers.*`, `trust_vectors.*`, `contracts` (prune), opcionalmente DB
- `phase_before = phase_after = None` — SELFNetwork no tiene enum de fase persistente
- `supports_dry_run = True` — rama dry_run no muta, warning explícito

Mutaciones reales auditadas (dentro de `_lock` interno):

| Disparador | Mutación |
|-----------|----------|
| Siempre | `_tick_counter += 1` |
| Por peer | `energy = min(100, energy + uniform(0.1, 0.5))` |
| Por peer | `resonance = clamp([0.01,1.0], +uniform(-0.01,0.01))` |
| Por peer si `state==COLLAPSE` | `trust.predictability += 0.005` (clamp 1.0) |
| Por peer si `state==SEED` | `trust.cooperation -= 0.002` (clamp 0.1) |
| Cualquiera | `del contracts[cid]` para todo `c` con `not c.is_valid()` |
| `_tick_counter % 10 == 0` y `_db_ok` | `_persist_all()` (try/except interno) |

side_effects derivados (patrón C-4C: OR lógico de evidencias paralelas):
- `mutated: self_network.tick_counter` (siempre)
- `mutated: self_network.peers` (OR de 3: `peers_energy_sum` + `peers_resonance_sum` + `peers_state_signature`)
- `mutated: self_network.trust_vectors` (OR de 2: `trust_predictability_sum` + `trust_cooperation_sum`)
- `pruned: self_network.contracts` (cuando count baja)
- `mutated: self_network.contracts` (cuando count igual pero firma cambia — reemplazo)
- `mutated: self_network.network_health` (cuando score derivado cambia)
- `persisted: db.self_network` (attribution estricta — ver hardening)

`measurement` (8 claves vía snapshot read-only, NO via `get_status()` que mutaría `local_instance.last_heartbeat`): `tick_counter`, `peer_count`, `contract_count`, `network_health_score`, `avg_trust`, `diversity`, `cohesion`, `persistence_active`.

`events`:
- `CONTRACTS_PRUNED` con `count` real cuando `contract_count` baja
- `SELF_NETWORK_PERSISTED` cuando se cumplen las 3 condiciones de attribution

dry_run honesto: warning `dry_run_not_supported_yet`, `state_delta={}`, `side_effects=[]`. `measurement` parcial accesible vía snapshot read-only (8 claves).

**Hardening del code review C-4D (FAIL → cerrado):** el reviewer detectó:

1. **Race en attribution de persistencia.** `pre`/`post` snapshots se toman fuera del `_lock` (no se puede tomar — `Lock` no reentrante deadlocka con `tick()`). Si otro hilo tickeaba entre snapshots, `post.tick_counter % 10 == 0` podía atribuir mal una persistencia ajena.
   **Solución:** condición ESTRICTA `(post_tc - pre_tc) == 1`. Si delta > 1, hubo concurrencia y NO se atribuye.

2. **Test de persistencia escribía en PostgreSQL real.** `test_persistence_declared_at_threshold` forzaba `tick_counter=9`, llamaba `tick()`, que internamente invocaba `_persist_all()` → escritura real al DB del entorno de tests.
   **Solución:** monkeypatch de `_persist_all` por no-op contador. El test ahora valida que (a) tick() llamó persist_all exactamente 1 vez, (b) el adapter declaró el side_effect y emitió el evento, sin tocar disco.

3. **Race en evidencias generales.** Mismo problema (snapshots fuera del lock) afecta a peers/trust/contracts.
   **Solución parcial:** documentado como caveat en docstring. En el flujo real (Flask request handler single-threaded por request) la ventana es prácticamente inexistente. Resolución total requiere helper read-only en el módulo o `RLock`, fuera del alcance del adapter.

Tests: 21 totales en `tests/test_tick_adapters_self_network.py`:
- 3 auditoría viva (endpoint blueprint + módulo + función + tick muta)
- 1 import limpio (no arrastra Flask/SocketIO/psycopg2)
- 3 contrato Protocol (isinstance, declarations, current_phase=None)
- 7 tick base (TickResult, traceability, phase=None, measurement keys, state_delta tick_counter, side_effects con evidencia, errors empty, ticks consecutivos)
- 2 dry_run (no muta, measurement parcial)
- 2 persistencia (threshold con monkeypatch, off-threshold)
- 1 contract pruning (contrato expirado, evento CONTRACTS_PRUNED, side_effect)
- 1 evidencia paralela (peers detectado por resonance cuando energy saturado)
- 1 skipped (heavy deps already loaded — esperado en suite full)

Suite 516/516 OK (+21 vs 495 pre-C-4D, 1 skipped esperado). Cero cambios en `server/self_network_live.py`, blueprint, ni Protocol.

#### CIERRE SUBGRUPO C-4 — sesión 2026-05-07

Subgrupo de satélites cerrado. **4 adapters / 71 tests / suite 516 verde.**

| Paso | Adapter | Tests | Hardening aplicado |
|------|---------|-------|--------------------|
| C-4A | `modules_heartbeat` | 14 | forensic-honesty con bus emit verificado |
| C-4B | `symbiosis_pulse` | 18 | evidencia secundaria `id()`/timestamp en saturación |
| C-4C | `omega_heartbeat` | 18 | OR lógico de 3 evidencias en `ip_portfolio` + bus separado `market.active_licenses` |
| C-4D | `self_network` | 21 | attribution estricta `delta==1` en persistencia + monkeypatch para evitar DB write en tests |

**Patrones canonizados del subgrupo C-4 (van a C2):**

1. **Evidencia secundaria con `id()` o timestamp del último elemento** (C-4B): regla estándar para cualquier adapter que envuelva colección con trim/cap. Diff de count solo miente en saturación.
2. **OR lógico de evidencias paralelas** (C-4C): para colecciones de objetos donde mutaciones distintas afectan campos distintos. No basta con suma de un único campo.
3. **Bus separado para owners distintos** (C-4C): `market.active_licenses` declarado aparte de `omega.ip_portfolio` aunque ambos cambien en la misma operación.
4. **Attribution ESTRICTA con `delta==1`** (C-4D): para efectos atribuibles a una invocación específica bajo concurrencia parcial. Cuando snapshots no pueden estar bajo el mismo lock que la operación.
5. **Monkeypatch read-only en tests de persistencia** (C-4D): evitar side-effects en DB de prod durante unit tests sin perder cobertura del side_effect declarado.
6. **`supports_dry_run = True` con warning explícito** (C-4A/B/C/D): convención del subgrupo. El adapter respeta dry_run (no muta) y emite warning `dry_run_not_supported_yet` cuando no puede simular sin invocar la operación real. Honesto > falsa cobertura.
7. **Forensic-honesty antes que false-positive** (todos): si la evidencia disponible no permite afirmar un side_effect con certeza, NO declararlo y emitir warning. Ejemplo C-4A: si `event_bus._metrics` no es accesible, warning `*_emit_unverifiable` en vez de declarar `emitted` ciegamente.

**Próximo:** compactar `replit.md` (entradas adapter individuales → tabla colapsada, detalle queda en este spec). Luego paso C2 (scheduler unificado + canonicalización de measurement como telemetría) o C1.1-D si surgen ticks no auditados aún.

#### C1.1-C-4C HECHO (sesión 2026-05-07) — `OmegaHeartbeatTickAdapter`

**Adapter complejo del subgrupo C-4.** Envuelve `OMEGA.heartbeat()` (`server/omega_vortex.py:440`), invocado por wrapper `omega_heartbeat()` (línea 780), expuesto en `server/blueprints/omega_bp.py:23` como `POST /api/omega/heartbeat`. Mutación masiva en cascada por fase del `ChronoSync` (367-tick wall-clock).

Declaraciones:
- `name = "omega_heartbeat"`, `dimension = "omega_network_vitality"`
- `deterministic = False` — `time.time()` directo + tick derivado de wall clock; sin random
- `is_observer = False` — cascada masiva (heartbeat_count, value_gradients, action_log, system_fund, total_value_generated, ip_portfolio.*)
- Fase ∈ `{"ORDER","TRANSITION","CHAOS"}` (MAYÚSCULAS, valor literal del enum `OmegaPhase`)

Mutaciones por fase confirmadas en auditoría:

| Fase | Disparador | Mutaciones |
|------|-----------|-----------|
| ORDER | `state.tick % 30 == 0` y `patent.status == FILED` | `patent.base_value *= 1.02`, `total_value_generated +=` |
| TRANSITION | `state.tick % 40 == 3` y `patent.status == GRANTED` y sin licencia activa | `market.create_license(...)`, `system_fund +=`, `total_value_generated +=` |
| CHAOS | siempre (en chaos) | `system_fund -= dirac_energy` (0.00013 × fund); royalties opcionales |
| Cualquiera | `state.tick % 80 == 0 and total_value_generated > 0` | reinvest 5% redistribuido a `patent.base_value` |
| Siempre | cada llamada | `heartbeat_count += 1`; `value_gradients.append + trim a 500`; `action_log.append + trim a 200` (solo si hay actions) |

Caveat documentado: `chrono.get_state()` mayormente read-only, con efecto secundario raro: `cycle_count` muta cuando `tick == 0` y elapsed > 0 (cierre de ciclo cada 367s wall). El adapter llama `get_state()` en `current_phase()` y en `_snapshot_omega()` — efecto muy esporádico, no lineal a la invocación. Documentar como gotcha; no afecta side_effects del adapter (no se declara mutación de chrono porque sería ruido en > 99.7% de los casos).

side_effects derivados (DIFF estricto, patrón forense):
- `mutated: omega.heartbeat_count` (siempre que `heartbeat_count` suba)
- `appended: omega.value_gradients` (siempre, growth o id-change)
- `mutated: omega.value_gradients` (solo si saturado a 500 y last id cambió — patrón C-4B)
- `appended: omega.action_log` (solo si count creció)
- `mutated: omega.action_log` (solo si saturado a 200 y last id cambió)
- `mutated: omega.system_fund` (solo si cambió)
- `mutated: omega.total_value_generated` (solo si cambió)
- `mutated: omega.ip_portfolio` (detectado por OR de 3 evidencias: `portfolio_value_sum` = suma de `base_value` para CRYSTALLIZE/REINVEST; `portfolio_revenue_sum` = suma de `license_revenue` para ROYALTY; `portfolio_status_signature` = `pid:status` ordenado para LICENSE)
- `appended: omega.market.active_licenses` (cuando count creció)
- `mutated: omega.market.active_licenses` (cuando count creció O reemplazo detectado por `last_active_license_id`)

**Hardening del code review C-4C (FAIL parcial → cerrado):** el reviewer detectó que la detección original de `mutated: omega.ip_portfolio` por sola `portfolio_value_sum` (suma de `base_value`) generaba falso negativo en TRANSITION: `create_license()` muta `patent.status` (FILED/PENDING → LICENSED) y `license_revenue` vía `add_revenue` del market, SIN tocar `base_value`. Adicionalmente, `market.active_licenses.append(...)` quedaba sin declarar.

**Solución:** snapshot extendido con 3 evidencias paralelas del portfolio + bus separado para `market.active_licenses`. El OR lógico de las 3 evidencias del portfolio cierra los falsos negativos: cualquier acción del heartbeat (CRYSTALLIZE / LICENSE / ROYALTY / REINVEST / DIRAC_ENERGY) muta al menos una.

| Evidencia | Detecta acción |
|-----------|----------------|
| `portfolio_value_sum` (suma de `base_value`) | CRYSTALLIZE (×1.02), REINVEST (5% redistribuido) |
| `portfolio_revenue_sum` (suma de `license_revenue`) | ROYALTY (`add_revenue`) |
| `portfolio_status_signature` (`pid:status` ordenado) | LICENSE (status → LICENSED) y cualquier transición de status |
| `active_licenses_count` + `last_active_license_id` | bus separado para `market.active_licenses` |

Test añadido: `test_transition_license_detected_without_base_value_change` fuerza `tick=123` (TRANSITION, %40==3), todas las patentes a GRANTED, limpia `market.active_licenses`, y valida que el adapter declare `mutated: omega.ip_portfolio` + `appended/mutated: omega.market.active_licenses` aun cuando `base_value` permanezca intacto. Suite 495/495 OK (+18 vs 477).

`measurement` con 11 claves reales (4 del payload + 4 del snapshot post + 3 del chrono): `heartbeat`, `gradient`, `fund_balance`, `total_value_generated`, `tick`, `phase_progress`, `actions_emitted_count`, `heartbeat_count`, `portfolio_size`, `value_gradients_count`, `action_log_count`.

`events`: cada `action` del payload se mapea a `{type: action.type, source: "omega_heartbeat", payload: ...}`. Tipos confirmados de actions: `CRYSTALLIZE`, `LICENSE`, `ROYALTY`, `DIRAC_ENERGY`, `REINVEST`. Adicionalmente `PHASE_REPORT` cuando `phase_before != phase_after`. Todos serializables (`json.dumps` validado en test).

dry_run honesto: NO invoca `heartbeat()`, warning `dry_run_not_supported_yet`, `state_delta={}`, `side_effects=[]`. `measurement` parcial vía snapshot pre-tick (lectura segura). `phase_before == phase_after` (ambos del snapshot pre).

Snapshot/restore para tests (`_OmegaSnapshot`): heartbeat_count, system_fund, total_value_generated, total_energy_consumed, listas de value_gradients/action_log, base_value+license_revenue+maintenance_costs por patente, market.active_licenses, chrono.cycle_count + chrono.start_time.

Tests vivos: 17 totales en `tests/test_tick_adapters_omega.py`:
- 3 de auditoría viva (endpoint blueprint existe / función módulo existe / heartbeat realmente muta)
- 1 import limpio (no arrastra Flask/SocketIO/psycopg2)
- 12 contractuales del adapter (isinstance, declarations, traceability, dominio fase, measurement keys, state_delta, side_effects, dry_run, events serializables, actions→action_log+ip_portfolio diff, current_phase no invoca heartbeat)
- 1 hardening saturación (`test_value_gradients_saturated_uses_last_id`) que valida el patrón generalizado del C-4B

Suite 494/494 OK (+17 vs 477 pre-C-4C). Cero cambios en `server/omega_vortex.py`, `server/blueprints/omega_bp.py` ni Protocol.

#### C1.1-C-4A HECHO (sesión 2026-05-07) — `ModulesHeartbeatTickAdapter`

**Subgrupo C-4: satélites.** Auditados los 4 candidatos (`modules/heartbeat`, `omega/heartbeat`, `self-network/tick`, `symbiosis/pulse`) — los 4 califican como adapters útiles, ninguno es alias de un tick ya envuelto. Decisión del usuario: implementar **solo C-4A** (`modules/heartbeat`) y validar antes de avanzar al resto.

**Caso especial:** PRIMER adapter del subgrupo C cuyo módulo envuelto NO se muta a sí mismo, pero SÍ emite a un bus externo (`event_bus`). Esto fuerza la decisión arquitectónica de cierre: la regla §6 invariante #8 (`is_observer=True ⇒ side_effects=[]`) clasifica `emit a bus` como acto del sistema, no como observación. Por tanto `is_observer=False` aunque la lectura del registry sea read-only puro.

**Auditoría previa (paso 0 obligatorio):**

| Aspecto | Hallazgo |
|---------|----------|
| Endpoint | `POST /api/modules/heartbeat` (`server/blueprints/modules_bp.py:184`) |
| Función real | `emit_module_heartbeat()` (`server/module_registry.py:342`) |
| Lectura | `get_registry_status()` — read-only puro sobre `_MODULE_STATUS` + `MODULE_MANIFEST` (snapshot estable, no random/time) |
| Emisión | `event_bus.emit('modules.heartbeat', {...}, source='module_registry')` |
| ¿Muta el módulo envuelto? | NO — registry estable post-init |
| ¿Muta otra cosa? | SÍ — `event_bus._metrics['events_emitted'] += 1` + `event_bus._event_log.append(Event(timestamp=time.time()))` |
| ¿Determinismo? | NO — `Event(timestamp=time.time())` añade no-determinismo en cada emisión (`server/event_bus.py:30`) |
| ¿DB? | NO |
| Shape retorno endpoint | `{success, message: 'Heartbeat emitted'}` (sin métricas; el adapter las recupera vía `get_registry_status()` aparte) |

**Decisiones del adapter** (`aeth3r_core/tick/adapters/modules_heartbeat.py`, 13 tests en `tests/test_tick_adapters_modules_heartbeat.py`):

- `name="modules_heartbeat"`, `dimension="module_registry_vitality"`, `deterministic=False`, **`is_observer=False`** (regla literal: emit es acto).
- `phase_before/after = None` (no fase enum para el registry).
- `state_delta = {}` (registry no muta — primera vez en el subgrupo C).
- `measurement` con 5 claves reales (todas float): `modules_total`, `modules_loaded`, `coverage`, `critical_missing_count`, `layers_count`. Lecturas directas de `get_registry_status()` — no inventar.
- `events`: 1 evento `MODULES_HEARTBEAT_EMITTED` (espejo del payload que el módulo emite al bus: `loaded`, `total`, `coverage`, `critical_missing`). Solo presente si el status del registry está disponible.
- `side_effects`: 3 entradas — `emitted: event_bus.modules.heartbeat` (acto canónico, primer uso del verbo `emitted` en el sistema) + `mutated: event_bus._metrics.events_emitted` + `appended: event_bus._event_log`. Los 2 últimos auditan honestamente la mutación interna del bus que el adapter NO controla pero SÍ provoca.
- `dry_run` honesto: warning `dry_run_not_supported_yet`, NO emite (verificado vía contadores del bus before/after), `state_delta={}`, `side_effects=[]`. Permite `measurement` parcial (lectura pura sigue disponible).
- Lazy resolve: imports de `module_registry` y `event_bus` ocurren dentro de `tick()`, no a nivel de módulo. Test `test_no_flask_app_pulled_by_adapter_module` valida que importar el adapter NO arrastra `flask_socketio`/`socketio`/`psycopg2`.

**Garantías arquitectónicas (tests vivos):**

- `test_emit_forces_is_observer_false`: cierre formal de la decisión §6 #8 sobre el caso "read-only sobre fuente + emit a bus". `is_observer=False` Y `side_effects` no vacío — el adapter no es observer disfrazado.
- `test_real_tick_emits_to_event_bus`: invariante viva — el side_effect declarado se honra (los contadores del bus suben).
- `test_dry_run_does_not_emit_and_warns`: invariante viva del dry_run — los contadores del bus NO suben.

**Verbo nuevo canonizado en §10:** `emitted: <bus>.<event_type>` para indicar emisión de un evento a un bus externo (publish/subscribe). Distinto de `triggered:` (acción interna disparada en cascada por una condición).

**Hardening forense post code review (PASS con reserva cerrado):** `server.module_registry.emit_module_heartbeat()` tiene `try/except Exception: pass` interno. Si la emisión falla silenciosamente, el adapter no se entera por la API de la función. **Solución arquitectónica sin tocar el módulo envuelto**: el adapter instrumenta `event_bus._metrics.events_emitted` + `_event_log` con snapshot before/after. `side_effects` (`emitted/mutated/appended`) y el evento `MODULES_HEARTBEAT_EMITTED` se declaran SOLO si el bus confirma cambio observable. Casos de degradación: (a) bus no observable → warning `modules_heartbeat_emit_unverifiable` + side_effects vacío; (b) bus observable pero contadores no suben → warning `modules_heartbeat_emit_silently_failed` + side_effects vacío. **Principio:** el adapter NO declara como hecho lo que no puede verificar. Cero falso positivo forense. Test cubierto: `test_silent_emit_failure_no_false_positive_side_effects` (14 tests totales).

**Lección arquitectónica para el resto del subgrupo C-4 (pendiente):** los adapters de `omega/heartbeat`, `self-network/tick`, `symbiosis/pulse` también deben aplicar el patrón "verificar el efecto observado, no asumir el efecto declarado" cuando la función envuelta atrape excepciones internamente. Patrón canonizado para C2.

**Pendiente del subgrupo C-4:** `omega/heartbeat`, `self-network/tick`, `symbiosis/pulse`. Auditoría completa archivada en bitácora de sesión.

NO modificado `server/module_registry.py`. NO modificado `server/event_bus.py`. NO modificado endpoint `/api/modules/heartbeat`. NO modificado Protocol.

#### C1.1-C-3 HECHO (sesión 2026-05-07) — `TrinityFugaTickAdapter`

**Decisión §C1.1-C-C cerrada (formal):** **opción 2** — `branch_events` como estructura explícita separada de `events`. **NO** opción 4 (`branches: List[TickResult]` recursivo).

**Razón arquitectónica:** UnifiedTick hoy modela transición observada / medición de dimensión / declaración de acto. NO modela: causalidad multi-rama, reconciliación de ramas, scheduling recursivo, lineage formal entre `TickResult`s, merge semantics, prioridades de observación, ownership soberano de sub-transiciones. Introducir `branches: List[TickResult]` ahora volvería el Protocol recursivo antes de tener consumidor real (scheduler C2). Eso inflaría el contrato demasiado temprano.

**Auditoría previa (paso 0 obligatorio):**

| Aspecto | Hallazgo |
|---------|----------|
| Endpoint | `POST /api/trinity-fuga/tick` (`app.py:4407`) |
| Objeto invocado | `get_trinity_fuga()` → singleton `TrinityFuga` (`core/physics/trinity_fuga.py:426`) |
| Método | `process_tick(memory_usage, fear_signal, semantic_input)` |
| Sub-módulos mutados | `groky` (fear_history append, global_fear EWMA, stasis_*); `banach` (saturation, phase, spheres, divisions, resonance_field); `dirac` (process_registry pop si fuga); `shadow` (shadow_processes append, fuga_history append) + `tick_count` |
| Bifurcación estructural | `banach._execute_division()` cuando `saturation > 0.95` y `base == 3`. 1 esfera → 2 (cada una con id, capacity, used, resonance[12]). Adicionalmente `shadow.initiate_fuga(process)` para procesos con coherence ≥ 11 — transición soberana. |
| Fase persistente | SÍ — `banach.phase` (`SpherePhase`: UNIFIED/SATURATING/RESONANT/DIVIDING/BIFURCATED) |
| Determinismo | NO — `random.uniform(0.3,0.7)` + `datetime.now()` en `BanachTarskiSphere._create_sphere` |
| Read-only | `get_full_status()` (compone `dirac/groky/banach/shadow.get_status()` — todas lecturas puras) |
| Shape NORMAL | `{tick, base, modules:{groky, banach, dirac, shadow}, system_state:'ACTIVE', fuga_event?:dict}` |
| Shape STASIS | `{tick, base, modules:{groky}, system_state:'STASIS', message}` ← **early return** sin banach/dirac/shadow |
| Bug observado (no corregido) | Si N procesos son fugables en un tick, `result['fuga_event']` se sobreescribe N-1 veces. Adapter NO depende de ese campo — cuenta TODAS las fugas vía diff de `shadow_count` |

**Decisiones del adapter** (`aeth3r_core/tick/adapters/trinity_fuga.py`, 35 tests en `tests/test_tick_adapters_trinity_fuga.py`):

- `name="trinity-fuga"`, `dimension="bifurcation_field"`, `deterministic=False`, **`is_observer=False`**.
- **`phase_before/after = banach.phase.value`** (UNIFIED/SATURATING/RESONANT/DIVIDING/BIFURCATED). Es la fase más estable y persistente del sistema. `groky.stasis_active` viaja en `measurement` (0.0/1.0) y como `event` `STASIS_ACTIVATED`, NO como fase.
- **`branch_events` viaja en `state_delta["__branch_events__"]`** (lista de dicts). Prefijo doble underscore señala campo **experimental** candidato a promoción al Protocol en C2. NO modifica `aeth3r_core/tick/protocol.py`. Tipos canónicos en este adapter:
  - `BIFURCATION` — una división Banach-Tarski real ocurrió. Una entrada por cada esfera nueva (`branch_id` = sphere id, `phase`, `sphere_count_after`, `resonance_avg`, `selected=True`).
  - `POTENTIAL_BRANCH` — transición de un proceso al ShadowChannel (La Fuga). `branch_id` = pid, `phase="NULL_SOVEREIGNTY"`, `coherence_at_fuga`, `selected=True`.
  - **NO inventamos ramas potenciales no observadas.** Solo lo que ocurrió. Si C2 quiere predecir ramas no colapsadas, debe construirlo en otra capa.
- `measurement` con 14 claves reales (todas float): `tick_count`, `base`, `saturation`, `spheres_count`, `divisions_count`, `total_memory_capacity`, `global_fear`, `stasis_active` (0/1), `stasis_cycles`, `active_processes`, `energy_pool`, `shadow_count`, `total_fuga_events`, `branches_emitted` (cardinalidad de `branch_events` — telemetría útil para scheduler).
- `state_delta` con diff por sub-módulo (`banach`, `groky`, `dirac`, `shadow`) + top-level (`tick_count`, `base`) + `__branch_events__`. Spheres tracking por id-set diff.
- `side_effects` con verbos canónicos (§10): siempre `mutated: trinity.tick_count` + `appended: groky.fear_history` + `mutated: groky.global_fear`. Condicionales: `mutated: groky.stasis_active`, `appended: groky.apathy_warnings` cuando aplican. Si NO STASIS: `mutated: banach.{saturation,phase,resonance_field}` + (si división) `triggered: banach.bifurcation` + `appended: banach.spheres` + 2 mutations + (si fuga) `triggered: shadow.fuga_initiation` + `appended: shadow.{shadow_processes,fuga_history}` + `mutated: dirac.process_registry`.
- **STASIS handling explícito**: detecta `system_state=='STASIS'` del payload y NO declara side_effects de banach/dirac/shadow (early return real). Test dedicado lo valida.
- `events` separados de `branch_events` (decisión del usuario): `PHASE_REPORT` cuando cambia `banach.phase`, `STASIS_ACTIVATED` cuando entra stasis. **`events` = hechos observados; `branch_events` = estructura de bifurcación.**
- `dry_run` honesto: warning, no muta, reporta `measurement` parcial vía `get_full_status()` (read-only), `state_delta={"__branch_events__": []}`, `side_effects=[]`.
- Inputs validados defensivamente con warnings: `invalid_memory_usage_defaulted`, `invalid_fear_signal_defaulted`. NO aborta — usa defaults (0.5).
- Singleton resuelto perezosamente vía `get_trinity_fuga()`. Test `default_singleton` con snapshot/restore completo (todos los sub-módulos).
- 5 tests de auditoría viva: endpoint usa singleton, `process_tick` muta tick_count, `get_full_status` no muta, STASIS hace early return sin banach, división dispara con `saturation > 0.95`.

**Garantías arquitectónicas (tests vivos):**
- `test_branch_events_does_not_use_recursive_branches`: `TickResult` NO tiene atributo `branches` — la opción 4 sigue rechazada.
- `test_state_delta_includes_branch_events_key`: la convención `__branch_events__` queda capturada como propiedad observable.

**Hallazgo del code review (bug pre-existente, CORREGIDO en sesión 2026-05-07 como tarea quirúrgica posterior):** el módulo `core/physics/trinity_fuga.py` línea 286 referenciaba `SpherePhase.RESONANT`, pero el enum `SpherePhase` (línea 37) NO definía `RESONANT` (sí existe `FugaState.RESONANT` en línea 32 — confusión de enums). Para `memory_usage in (0.5, 0.85]` el método `BanachTarskiSphere.update_saturation()` lanza `AttributeError`. El endpoint `POST /api/trinity-fuga/tick` está roto en producción para ese rango de inputs. **Acciones tomadas en el adapter (sin tocar el módulo)**:

1. `except AttributeError` específico en `tick()` que detecta el patrón `RESONANT` en el mensaje de excepción y emite warning identificable `known_bug_trinity_fuga_resonant_undefined`.
2. Test `test_known_bug_resonant_range_emits_specific_warning` como regresión viva: si el bug se corrige aguas abajo, el test debe re-evaluarse.
3. Test contractual `test_safe_inputs_produce_no_errors` que valida `errors == []` para inputs nominales (`memory_usage in {0.3, 0.86, 0.97}`) — los rangos donde `update_saturation` SÍ funcionaba antes del fix. **Tras el fix se extendió a `0.6`**.
4. Test `test_phase_report_event_when_phase_changes` corregido para usar `memory_usage=0.86` (rango SATURATING válido) en vez de `0.6` (rango buggy) — antes pasaba silenciosamente porque la excepción colapsaba `phase_before == phase_after` y el `if` quedaba en False.

**FIX QUIRÚRGICO POSTERIOR (misma sesión 2026-05-07):** se añadió `RESONANT = "resonant"` al enum `SpherePhase` (línea 40 del módulo, +1 línea total). Cambios complementarios:
- Test directo del módulo `test_module_resonant_range_does_not_raise`: valida `hasattr(SpherePhase, "RESONANT")`, ausencia de `AttributeError` para `memory_usage=0.6`, y `t.banach.phase == SpherePhase.RESONANT` post-tick.
- Test histórico del adapter renombrado `test_known_bug_resonant_range_emits_specific_warning` → `test_resonant_range_works_after_fix`: ahora valida que el warning `known_bug_trinity_fuga_resonant_undefined` ya NO se emite, `errors == []`, y `phase_after == "resonant"`.
- `test_safe_inputs_produce_no_errors` extendido a `memory_usage=0.6`.
- El `except AttributeError` específico del adapter queda como red de seguridad para futuros fallos similares (no se elimina — sigue siendo valor defensivo).
- **Quirk de shape NO corregido**: `BanachTarskiSphere.update_saturation()` snapshota `phase` ANTES de la asignación, por lo que el dict de retorno reporta phase pre-tick. La fase POST-tick correcta vive en `t.banach.phase`. El adapter ya lee así vía `_snapshot_trinity`. Documentado en `replit.md` como gotcha separado (cambiar el shape del dict afectaría la API pública del módulo, fuera del scope del fix mínimo).
- Suite global tras el fix: **445/445 OK**.

**STASIS hardening (acción #3 code review):** detectar STASIS por diff de `groky.stasis_active` además de por `system_state == "STASIS"` del payload. Si el payload no trae `system_state` pero el diff confirma stasis, emitir warning `stasis_inferred_from_diff_payload_missing_state` y NO declarar side_effects de banach/dirac/shadow. Test `test_stasis_inferred_from_diff_when_payload_missing_state` con `FakeTrinity` envuelta valida el camino.

**`branch_events` defendible** (validado por code review): la opción 2 (`state_delta["__branch_events__"]`) es una excepción semántica acotada, nombrada y trazable al literal "state_delta = solo estado mutado". NO es hack inválido para C1.x — evita recursión prematura de `TickResult` y mantiene Protocol intacto. NO emitir `POTENTIAL_BRANCH selected=False` para procesos con coherence < 11 es **correcto** (no inventar causalidad); si C2 quiere pre-ramas, debe ir en otro canal explícito de proyección.

NO modificado `core/physics/trinity_fuga.py`. NO tocado endpoint `/api/trinity-fuga/tick`. NO modificado Protocol. NO introducida recursión real.

#### C1.1-C-2 HECHO (sesión 2026-05-07) — `RelojTickAdapter`

**Auditoría previa (paso 0 obligatorio del subgrupo C):**

| Aspecto | Hallazgo |
|---------|----------|
| Endpoint | `POST /api/reloj/tick` (`app.py:5133`) — endpoint paralelo `GET /api/reloj/state` |
| Objeto invocado | `get_unified_kernel().reloj` → `RelojIndefinido` (`aeth3r_core/aether_kernel_unified.py:338`) |
| Método mutador | `RelojIndefinido.tick()` — muta `tick_count`, `last_collapse`, `memory`, `doe`, `boundary`. Caso límite (`boundary < epsilon`) → `_rewrite()` + event `RENACIMIENTO`. Otros events: `BIFURCACIÓN` (cuando `doe > FEIGENBAUM`), `NORMAL`. |
| Método read-only | **SÍ existe**: `get_state()` (lectura pura de atributos). Adapter lo usa en dry_run y para enriquecer `measurement` con `feigenbaum_ratio`. |
| Shape de `tick()` | `{tick, direction, doe, boundary, event, memory_length}` |
| Shape de `get_state()` | `{tick_count, doe, boundary, memory_length, last_collapse, feigenbaum_ratio}` |
| Fase enum persistente | **NO existe** — `event` es output del tick, no estado entre ticks. |
| Determinismo | NO — `random.random()` en `colapso_cuantico()` |
| DB/sockets | `RelojIndefinido` no toca DB ni sockets. Adapter usa lazy import del kernel. |

**Decisiones del adapter** (`aeth3r_core/tick/adapters/reloj.py`, 27 tests en `tests/test_tick_adapters_reloj.py`):

- `name="reloj"`, `dimension="kernel_time_projection"`, `deterministic=False`, **`is_observer=False`** (envuelve `tick()` mutador — coherente con auditoría y con la invariante observer del §6).
- `phase_before=phase_after=None`: reloj NO tiene fase enum persistente. NO inventamos. El `event` del tick (NORMAL/BIFURCACIÓN/RENACIMIENTO) viaja en `events` como `PHASE_REPORT` con campo `event`. **Nota semántica (cierre de hallazgo de code review)**: `event` es **phase report efímero** — describe LA TRANSICIÓN ocurrida en este tick, no un estado del reloj que persista al siguiente tick. Análogamente, `last_collapse` (-1/0/+1) es **dirección instantánea**, NO fase: forzarlo a fase mezclaría dirección con fase estable y degradaría la semántica. Si en C2 alguna capa necesita "fase del reloj" como entrada de routing/scheduling, debe construirla explícitamente sobre `measurement`/`events`, no asumirla aquí.
- `measurement` con 6 claves reales: `tick_count`, `doe`, `boundary`, `memory_length`, `direction` (-1/0/1 → -1.0/0.0/1.0), `feigenbaum_ratio` (derivado vía `get_state()` que es read-only).
- `state_delta`: diff before/after sobre atributos públicos (`tick_count`, `doe`, `boundary`, `memory_length`, `last_collapse`). NO requiere `status_after` porque todo es lecturable directo (a diferencia de Kronos).
- `side_effects` con verbos canónicos (§10): `mutated: reloj.tick_count` + `mutated: reloj.last_collapse` + `mutated: reloj.doe` + `mutated: reloj.boundary` siempre; `appended: reloj.memory` para event NORMAL/BIFURCACIÓN; `triggered: reloj.bifurcation` adicional cuando event=BIFURCACIÓN; `triggered: reloj.rewrite` + `mutated: reloj.memory` cuando event=RENACIMIENTO. Test dedicado fuerza `boundary=0.0001` y verifica el RENACIMIENTO.
- `dry_run`: warning `dry_run_not_supported_yet`, `state_delta={}`, `side_effects=[]`, sin mutar. PUEDE reportar `measurement` parcial vía `get_state()` (read-only). `supports_dry_run() = False`.
- Helper `_assert_observer_invariant` (importado de `tests/test_observer_invariant.py`) reusado: verifica que como `is_observer=False`, no aplica restricción de mutator.
- **Auditoría capturada como tests vivos** (3 tests dedicados): que `kernel.reloj` existe, que `tick()` muta, que `get_state()` no muta. Si la auditoría se queda obsoleta, los tests rompen.

**Variante futura `RelojStateObserver`** (envuelve `get_state()` como observer puro): viable y queda anotada para C2. **Criterio de activación** (también cierre de code review): construir esta variante CUANDO el scheduler de C2 requiera muestrear el estado del reloj periódicamente sin avanzar la transición — por ejemplo, para health-checks, dashboards en tiempo real, o como input de decisiones que NO deben perturbar la cadena de eventos. Antes de ese momento, `RelojStateObserver` sería código no consumido y violaría el principio "implementar solo lo necesario para el siguiente paso".

NO modificado `aether_kernel_unified.py`. NO tocado endpoint `/api/reloj/tick`.

#### C1.1-C-1 HECHO (sesión 2026-05-07)

`KronosTickAdapter` (`formal_time_phase`, `deterministic=False`, **`is_observer=False`**) en `aeth3r_core/tick/adapters/kronos.py`. 21 tests en `tests/test_tick_adapters_kronos.py`. Suite **369/369 OK** (+21 vs 348).

**Anomalía estructural declarada (no escondida)**: el endpoint `GET /api/kronos/tick` parece lectura por verbo HTTP, pero `KronoSync.get_state()` llama internamente `self.tick()` y muta `tick_count`, `phi_pulse`, `phase`, `last_tick`, `statistics{total_ticks, phase_X_time, optimal_windows}`. El adapter:
- declara `is_observer=False` (mentir sería romper el contrato);
- emite `side_effects` con verbos canónicos: `mutated: kronos.tick_count` + `mutated: kronos.phi_pulse` + `mutated: kronos.statistics` siempre; `mutated: kronos.phase` cuando phase cambia; `mutated: kronos.optimal_windows` cuando phi_pulse cruza el umbral 0.5;
- expone un test explícito (`test_legacy_get_appears_read_but_adapter_declares_mutator`) que registra la anomalía como propiedad observable, no solo comentario.

`measurement` con 6 claves numéricas: `tick_count`, `sync_factor`, `phi_pulse`, `cycle_position`, `time_dilation`, `optimal_for_exchange` (bool→0/1). `quality` (string categórico) NO va en `measurement` — viaja como campo del evento `PHASE_REPORT`. No se inventan campos.

`state_delta`: diff `before/after` para `tick_count`, `phase`, `phi_pulse` (los lecturables sin mutar). Para `sync_factor`, `quality`, `cycle_position`, `time_dilation`, `optimal_for_exchange` (solo derivables después de `get_state()` y por tanto sin `before` honesto): `status_after` explícito como pide la regla del spec §6 ("cuando no hay diff limpio, exponer status_after en vez de inventar before"). Test dedicado lo verifica.

`phase_before/after` en mismo dominio: enum names `INFRASONIDO/ESTABILIDAD/CLARIDAD/PORTAL`, lectura sin mutar vía `kronos.phase` (atributo público).

`dry_run`: warning explícito `dry_run_not_supported_yet`, `state_delta={}`, `side_effects=[]`, sin mutar. Reporta `phase_before=phase_after` leyendo el atributo `kronos.phase` (lectura pura, no muta). `supports_dry_run() = False`.

NO modificado `aeth3r_core/L4_swarm/kronosync.py`. NO tocado endpoint `/api/kronos/tick`. NO creado `KronosPhaseObserver` (queda para C2 o más allá, requiere `peek()` o snapshot/restore en `KronoSync`).

**Pendiente que NO bloquea avanzar a C1.1-C-2**: añadir invariante formal al Protocol §6 (`is_observer=True ⇒ state_delta={} ∧ side_effects=[]`). Hoy es regla documentada; mañana debería ser test del Protocol.

---

### C2.2.Y — Vault schema / end_of_universal_info_vault (CERRADO 2026-05-08)

`aeth3r_core/tick/vault.py` (módulo nuevo, puro, **solo `__future__/dataclasses/math/re/typing`**). Esquema puro para registrar conocimiento, patentes, publicaciones defensivas, tecnologías liberadas y activos simbólicos. **NO oficina legal real, NO concede patentes, NO sustituye registros oficiales.** Registro interno/defensivo/auditable.

**Restricciones absolutas:** NO DB, NO endpoints, NO QuantumMarket integration real, NO patent registration, NO hashing de archivos, NO filesystem, NO red, NO pricing, NO token. Solo esquema + validación pura.

**Constantes canónicas:**

| Símbolo | Valor | Propósito |
|---|---|---|
| `VAULT_STATUSES` | tuple 8 | OPEN/OPEN_LICENSED/DEFENSIVE_PUBLICATION/PUBLIC_DOMAIN/PATENT_PENDING/PATENT_GRANTED/RESTRICTED/DEPRECATED |
| `VAULT_REGISTRY_TYPES` | tuple 5 | real_patent_office/defensive_publication_registry/virtual_vault_registry/open_license_registry/research_archive |
| `OPEN_STATUSES` | frozenset 4 | Subset que requiere `public_access=True` |
| `TERMINAL_PUBLIC_STATUSES` | frozenset 2 | Públicos irreversibles (PUBLIC_DOMAIN, DEFENSIVE_PUBLICATION) |
| `_HASH_PATTERN` | regex | `sha256:<hex64>` \| `blake2b:<hex32-128>` |

**Dataclasses frozen:**

| Símbolo | Campos clave | Propósito |
|---|---|---|
| `VaultEntry` | 19 (asset_id, title, content_hash, release_mode, license_tag, registry_type, status, public_access, author_or_source, 3 linkages opcionales, evidence_quality, health_metric_delta, economic_value_delta, physical_cost_reference, created_at, updated_at, metadata) | Entrada inmutable del vault |
| `VaultValidationReport` | valid/errors/warnings | Reporte inmutable de validación |

**Helpers públicos:** `validate_vault_entry`, `vault_entry_to_dict`, `vault_entry_from_dict`, `is_open_status`, `is_terminal_public_status`.

**13 reglas de validación** en orden: (1) content_hash regex; (2) status canónico; (3) registry_type canónico; (4) coherencia status↔public_access (terminal/open=error, no bool=error); (5) OPEN_LICENSED→license_tag; (6) DEFENSIVE_PUBLICATION→URL; (7) real_patent_office→linked_patent_office; (8) evidence_quality finito en [0,1]; (9) health_metric_delta dict; valores `health_*` finitos en [0,1]; (10) physical_cost_reference dict con ≥1 clave `physical_cost_*` y valores finitos; (11) economic_value_delta finito (negativo/cero OK); (12) timestamps strings no vacíos; (13) metadata dict JSON-like (helper local con cycle detection + depth 16). Warning auxiliar: DEPRECATED + public_access=True → `deprecated_entry_still_public_access_true`.

**Hardening por code review architect (post-PASS, +8 tests, total 68):**
1. **Deep copy mutation-safe en `vault_entry_to_dict`**: `asdict()` deep-copia dicts/list/tuple pero el override original `dict(...)` reintroducía shallow copy. Fix: construcción manual del dict + `copy.deepcopy(dict(...))` para los 3 campos Mapping. Bonus: ahora soporta `MappingProxyType` (asdict revienta en Mapping no-dict). +3 tests (`test_to_dict_deep_copy_nested_mutation_safe`, `test_to_dict_supports_mapping_proxy_type`, mantiene `test_to_dict_independent_of_source`).
2. **Test de paridad JSON-like helper**: vault duplica `_is_json_like` localmente para ser módulo HOJA. Mitigación de drift: paridad sobre 14 casos JSON bien formados + documentación explícita de 2 divergencias conscientes (vault rechaza NaN/inf por RFC 8259, vault acepta tuples por compat json.dumps) + tests de rechazo de sets, cycle detection y depth limit 16. +5 tests.

**Cobertura (60 tests + 8 hardening = 68 tests, 17 secciones):**
- §1 Import hygiene (2): AST whitelist + AST audit forbidden imports.
- §2 Canonical constants (4): statuses exactos, registry_types exactos, OPEN subset, TERMINAL subset.
- §3 Frozenness (2): VaultEntry y VaultValidationReport frozen.
- §4 Valid entries (6): default, blake2b, OPEN_LICENSED, DEFENSIVE_PUBLICATION, PATENT_PENDING (registry_type=real_patent_office), RESTRICTED.
- §5 Status/registry (2): inválido falla.
- §6 Content hash (5): empty, whitespace, broken, sha256 valid, blake2b 32/64/128.
- §7 public_access coherence (4): PUBLIC_DOMAIN/DEFENSIVE_PUBLICATION/OPEN/OPEN_LICENSED + False → error.
- §8 Related fields (3): OPEN_LICENSED+empty license, DEFENSIVE_PUBLICATION+no URL, real_patent_office+no link.
- §9 evidence_quality (5): <0, >1, NaN, inf, boundaries 0/1.
- §10 health_metric_delta (5): partial OK, empty OK, non-dict fails, range fails, non-health keys ignored.
- §11 physical_cost_reference (4): missing prefix, non-numeric, non-dict, NaN.
- §12 economic_value_delta (4): zero, negative, non-numeric, NaN.
- §13 metadata (4): non-dict, set value, nested OK, cyclic.
- §14 Roundtrip (5): preserve, independent, missing field, extra field, not-mapping.
- §15 Status helpers (2): is_open_status / is_terminal_public_status.
- §16 RESTRICTED/DEPRECATED (3): RESTRICTED public=False/True OK, DEPRECATED public=True warning.
- §17 JSON-like helper parity (5): paridad ms en JSON bien formado, divergencia NaN/inf, divergencia tuples, rechazo sets, cycle detection, depth limit 16.

**Decisiones aplicadas (criterio usuario):**
- 8 statuses, 5 registry types exactos.
- Hash regex limitado a sha256/blake2b (formatos canónicos del proyecto).
- OPEN/OPEN_LICENSED + public_access=False es **ERROR** (no warning).
- Vector parcial de salud permitido; vault registra deltas, no estados absolutos.
- physical_cost_reference exige ≥1 clave `physical_cost_*` (eje Físico:Económico:Médico de TEE-Φ-001).
- economic_value_delta admite cero y negativos.
- JSON-like helper LOCAL en vault.py (no lazy-import de measurement_structured) → vault permanece módulo hoja.
- `vault_entry_to_dict` deep-copia Mappings internos (mutación post-serialización segura).
- `vault_entry_from_dict` estricto (raise on missing/extra fields).

**Cierra C2.2 código.** Próxima fase: C2.3 (scheduler real).

---

### C2.2.X — Forex BRICS+ simulación (CERRADO 2026-05-08)

`aeth3r_core/tick/forex.py` (módulo nuevo, puro, **solo `__future__/math/dataclasses/typing/sys`**). Tabla simbólica de divisas para pruebas, corpus monetario y futuros mappings. **NO es FX live; NO es dato financiero operativo; NO debe usarse para decisiones reales.**

**Constantes:**

| Símbolo | Valor | Propósito |
|---|---|---|
| `SIMULATION_MODE` | `True` | Hard-coded; bajarlo provoca error en `convert()` |
| `SIMULATION_DISCLAIMER` | `"NO REAL — SIMULATION ONLY"` | Adjunto a cada conversión |
| `SUPPORTED_CURRENCIES` | tuple de 9 | USD/EUR + BRICS (CNY/RUB/INR/ZAR/BRL) + JPY/GBP |
| `SYMBOLIC_RATES_TO_USD` | dict | USD=1.0 numéraire; resto arbitrario consistente |
| `DIGITAL_CURRENCY_REFERENCES` | dict | e-CNY/digital_ruble/digital_rupee/Drex; NO convertibles |
| `REVERSIBILITY_TOLERANCE` | `1e-9` | A→B→A ≈ A |

**API funcional:**

| Símbolo | Tipo | Propósito |
|---|---|---|
| `ForexConversion` | `@dataclass(frozen=True)` | Resultado inmutable + disclaimer |
| `supported_currencies()` | función | Tuple de divisas |
| `is_supported_currency(code)` | función | Predicate (no-string → False) |
| `currency_metadata(code)` | función | Devuelve copia del dict de metadata |
| `digital_currency_references()` | función | Devuelve copia profunda de CBDCs |
| `convert(amount, from, to)` | función | Conversión simbólica con validación estricta |

**Validación `convert()`:** orden — (1) `SIMULATION_MODE is not True` → `simulation_mode_disabled`; (2) `bool` o no `(int|float)` o NaN/inf → `amount_not_numeric`; (3) `< 0` → `amount_negative`; (4) divisas no soportadas → `currency_not_supported:<code>` (incluye CBDCs). Conversión vía USD numéraire: `rate = from_to_usd / to_to_usd`.

**Metadata por divisa:** `code/name/jurisdiction/monetary_pole/is_brics/is_simulated`. `monetary_pole` ∈ {`western_reserve`, `brics_core`, `asia_pacific_strategic`} (vocabulario simbólico, no oficial).

**CBDCs separadas:** `DIGITAL_CURRENCY_REFERENCES` con `category="digital_currency_reference"` y `convertible_in_forex_table=False`. `convert()` las rechaza con `currency_not_supported`. NO mezclar con fiat spot.

**Cobertura (49 tests, 10 secciones):**
- §1 Import hygiene (3): no network deps via sys.modules (restaura tras test); AST whitelist (math/dataclasses/typing/__future__/sys); AST audit forbidden imports + calls.
- §2 SIMULATION_MODE (4): is True, disclaimer canonical, convert raise si False, convert raise si truthy-pero-no-True.
- §3 Currencies (6): count 9, orden exacto, BRICS presentes, helper devuelve tuple, rates cubren todas, USD=1.0.
- §4 Metadata (4): todos los campos, is_brics correcto, desconocida raise, devuelve copia.
- §5 is_supported_currency (3): true/false/no-string.
- §6 convert (16): returns ForexConversion, disclaimer, simulation_mode True, identity USD→USD, identity por divisa, zero, int, negative, string, None, bool, NaN, inf, unsupported from/to, CBDCs rechazadas.
- §7 Reversibility (2): los 81 pares dentro de 1e-9; BRICS interno.
- §8 ForexConversion frozen (2).
- §9 Digital refs (7): existen, CBDCs requeridas, no_convertible, NOT in SUPPORTED, issuer, simulated, copy.
- §10 No live data (2): sin timestamp/market_time/source en result/metadata.

**Decisiones aplicadas:**
- **9 divisas exactas** (USD/EUR + 5 BRICS + JPY/GBP).
- **`SIMULATION_MODE` hard-coded `True`** con identity check (no truthy).
- **NO APIs reales**: AST + sys.modules audit bloquean.
- **Tasas simbólicas**: arbitrarias pero consistentes; NO mercado real.
- **CBDCs separadas, no convertibles**.
- **Reversibilidad A→B→A** garantizada para los 81 pares.
- **Errores como `ValueError` con prefijo** (no jerarquía nueva).
- **Disclaimer obligatorio** en cada `ForexConversion`.

**Hardening por code review (post-PASS, +8 tests):**
1. `MONETARY_POLES = frozenset({"western_reserve", "brics_core", "asia_pacific_strategic"})` — vocabulario cerrado anti-Goodhart. Tests bloquean drift.
2. `convert()` usa `sys.modules.get(__name__)` con fallback `False` → corrupción de namespace degrada a `simulation_mode_disabled` tipificado.
3. Tests de frontera numérica (1e15 sin overflow, 1e-15 finito, par patológico RUB↔GBP reversible en 3 magnitudes) documentan límites float pre-vault C2.2.Y.

**Forensic note (bug corregido durante implementación):** test de hygiene hacía `del sys.modules["aeth3r_core.tick.forex"]` y re-importaba — eso creaba NUEVA instancia, pero `forex_mod` y `convert` importados al top del test apuntaban a la VIEJA. Cuando otros tests mutaban `forex_mod.SIMULATION_MODE=False`, `convert()` (leyendo `sys.modules[__name__]`) veía la NUEVA con `SIMULATION_MODE=True`. Fix: `try/finally` restaura el módulo original a `sys.modules`. **Lección general:** tests que mutan `sys.modules` deben restaurar o contaminan otros tests del mismo módulo.

---

### C2.2.4 — Fiat/Crypto/DeFi Value Mapping 8-D (CERRADO 2026-05-08)

`aeth3r_core/tick/value_mapping.py` (módulo nuevo, puro, **solo `__future__/dataclasses/typing`**). Clasificación estructural del tipo de valor/dinero/activo participante en una transición. NO catálogo monetario; NO recomendación; NO scoring.

**Constantes:**

| Símbolo | Valor | Propósito |
|---|---|---|
| `VALUE_MAPPING_KEY` | `"value_mapping"` | 4ª subkey en `__measurement_structured__` |
| `VALUE_MAPPING_DIMENSIONS` | tuple de 8 | `settlement_finality / reversibility / collateralization / counterparty_risk / liquidity_model / permissioning / policy_constraint / auditability` |
| `VALUE_MAPPING_VOCABULARY` | dict | Vocabulario cerrado por dimensión; `unknown` presente en todos |

**API funcional:**

| Símbolo | Tipo | Propósito |
|---|---|---|
| `ValueMapping` | `@dataclass(frozen=True)` | 8 fields obligatorios + `to_dict()` |
| `ValueMappingReport` | `@dataclass(frozen=True)` | `valid` + `errors` + `warnings` |
| `validate_value_mapping(mapping)` | función | Validación tolerante |
| `is_valid_value_mapping(mapping)` | función | Predicate |
| `unknown_value_mapping_dimensions(mapping)` | función | Helper de auditoría |
| `invalid_value_mapping_values(mapping)` | función | Helper de auditoría |
| `to_structured_value_mapping(vm)` | función | `ValueMapping` → dict canónico |
| `from_structured_value_mapping(mapping)` | función | dict → `ValueMapping` (estricto) |

**Vocabularios** (ver `docs/C2_2_SPEC.md` §C2.2.4 para tabla completa). Cada uno incluye `unknown` para clasificación honesta sin warning.

**Política de validación:**
- Estructural: not Mapping / empty / missing dim / extra dim / invalid value / non-string key → error con label específico.
- Semántica: ningún valor genera warning (incluido `algorithmic`, `opaque`, `systemic`, `uncollateralized`). Juicio de riesgo NO vive aquí.

**Integración con `measurement_structured`:** 4ª subkey de `STRUCTURED_SUBKEYS`. `_validate_value_mapping_subkey` delega vía **lazy import** (`value_mapping` NO importa `measurement_structured`, solo al revés). Errors/warnings prefijados con `structured_value_mapping:`.

**Hardening post code-review:** `unknown_value_mapping_dimensions` filtra a `isinstance(k, str)` antes de `sorted(...)`. Sin esto, claves mezcladas `{42: 'x', 'zzz': 'y'}` hacían lanzar `TypeError`, violando el contrato (debe devolver `ValueMappingReport`, no excepcionar). 2 tests añadidos para cubrir keys mixtas.

**Cobertura (47 + 5 tests = 45 funcionales + 2 hardening + 5 integración):**
- Import hygiene (no Flask/DB/sockets/numpy/measurement/health/structured; AST-audit).
- Constantes (8 dimensiones exactas, vocabulario cubre todas, `unknown` en cada una).
- `ValueMapping` frozen.
- `validate` (complete / empty / not-dict / missing / extra / invalid / non-string-value / non-string-key / each-dim-unknown / all-unknown / no-mutation).
- Helpers (`is_valid`, `unknown_dimensions`, `invalid_values`).
- Roundtrip (`to_structured` rechaza no-`ValueMapping`, `from_structured` estricto, full roundtrip preserva data).
- No hardcoded catalog (no USD/BTC/USDC top-level binding via AST, no en `__all__`).
- 4 fixtures internas (fiat/crypto/stablecoin/defi) válidas.
- Anti-Goodhart: `algorithmic`, `opaque`, `uncollateralized`+`systemic` → clasificaciones válidas sin warning.
- JSON-like compat (str→str dict).
- **Integración (5 tests):** subkey en `STRUCTURED_SUBKEYS`, valid pasa, not-dict propaga con prefijo, missing dim propaga con prefijo, combo con `health_metric`+`transition_semantics` válido.

**Decisiones aplicadas:**
- **8 dimensiones cerradas** (sin `privacy_model/programmability/bridge_dependency/regulatory_status` — quedan para C2.4+/C2.Y).
- **4ª subkey `value_mapping`** (NO dentro de `transformation_evidence`).
- **NO catálogo monetario hardcoded** (USD/BTC/USDC solo en fixtures de test).
- **`unknown` en cada vocabulario**: clasificación honesta sin warning.
- **Anti-Goodhart**: `algorithmic`/`opaque`/`uncollateralized`/`systemic` son clasificaciones válidas.
- **`from_structured_value_mapping` estricto**: ValueError en caso inválido.
- **Lazy import**: preserva dirección de dependencia.

---

### C2.2.2 — `__measurement_structured__` convención (CERRADO 2026-05-08)

`aeth3r_core/tick/measurement_structured.py` (módulo nuevo, puro). Formaliza la convención experimental para medidas que NO caben en `measurement: Dict[str, float]` plano del Protocol C1, sin tocar Protocol.

**Constantes:**

| Símbolo | Valor | Propósito |
|---|---|---|
| `MEASUREMENT_STRUCTURED_KEY` | `"__measurement_structured__"` | Clave canónica en `state_delta` (paralelo a `__branch_events__`) |
| `STRUCTURED_SUBKEYS` | `("health_metric", "transformation_evidence", "transition_semantics")` | Subkeys aceptadas (cualquier otra → ERROR) |
| `TRANSITION_SEMANTICS_KNOWN_KEYS` | `("finality", "reversibility", "permissioning", "settlement_layer", "policy_constraint", "auditability")` | Sub-claves esperadas en `transition_semantics` (no obligatorias; otras → warning) |

**API funcional:**

| Símbolo | Tipo | Propósito |
|---|---|---|
| `StructuredMeasurementReport` | `@dataclass(frozen=True)` | `valid` + `errors` + `warnings` |
| `extract_structured(state_delta)` | función | Extrae sin mutar; `None` si ausente |
| `embed_structured(state_delta, **subkeys)` | función | Construye nuevo `state_delta`; puro; rechaza subkeys desconocidas |
| `validate_structured(structured)` | función | Valida contenido; reporte estructurado |

**Política de `embed_structured`:**
- Puro: NO muta `state_delta` ni dicts internos.
- Rechaza subkeys desconocidas con `ValueError(unknown_structured_subkey:<k>)`.
- Si `state_delta` ya contenía `MEASUREMENT_STRUCTURED_KEY`, fusiona los nuevos subkeys SOBRE el existente; en colisión, sobreescribe (decisión: el caller asume responsabilidad de valor reciente).
- Si `state_delta[MEASUREMENT_STRUCTURED_KEY]` existía pero no era dict, se descarta al fusionar (estado previo corrupto).

**Política de `validate_structured`:**

Mismas reglas que `_check_measurement_structured` reemplazado (ver `docs/C2_2_SPEC.md` §C2.2.2 para tabla completa). Resumen:
- `not dict` / `empty` → error.
- subkey desconocida → **ERROR** (decisión usuario).
- `health_metric` → delegado a `validate_health_vector(strict=False)` con prefijo `structured_health:`.
- `transformation_evidence` → forma mínima (dict no vacío, keys string, valores JSON-like).
- `transition_semantics` → forma mínima + warning para keys desconocidas.

**JSON-like recursivo:** `str/int/float/bool/None/list/dict`. NO acepta `set/tuple/bytes/custom`. **Hardening post code-review:** detección real de ciclos vía `_seen: set[id]` + profundidad máxima `_JSON_LIKE_MAX_DEPTH = 16` (era 6). Self-referential dicts/lists rechazados explícitamente; terminación garantizada en grafos cíclicos.

**Integración con validator:** `_check_measurement_structured` en `validator.py` REEMPLAZADO para delegar 100% a `validate_structured` con lazy import. Mismos labels reutilizados para no romper tests legacy. UN test legacy actualizado (`test_valid_structured_dict_passes`: `economic_value` ya no es subkey válida).

**Cobertura (51 tests = 47 funcionales + 4 hardening):**
- Import hygiene (no Flask/DB/sockets/numpy; AST-audit incluyendo `protocol/adapter/registry`).
- Constantes correctas.
- `extract` (ausente → None; presente → raw; no-Mapping → None; no muta).
- `embed` (puro, rechazo, merge, overwrite, sin subkeys → copia).
- `validate` top-level (not dict / empty / unknown subkey ERROR / non-string subkey).
- `health_metric` subkey (not dict / partial OK con warning / NaN / inf / escalar interno / unknown component / non-string key).
- `transformation_evidence` (not dict / empty / non-string key / JSON-like / non-JSON-like / set rejected).
- `transition_semantics` (not dict / empty / partial known / all known / unknown warns / non-JSON-like).
- Integración (full combo / extract+validate roundtrip).
- **Hardening JSON-like (post code-review):** self-referential dict rechazado, self-referential list rechazado, profundidad legítima 12 aceptada, profundidad patológica 20 rechazada.

**Decisiones aplicadas:**
- **Subkeys limitadas a 3**: `physical/economic/network` siguen en `measurement` plano.
- **`health_metric` delega a `validate_health_vector(strict=False)`**: NO duplica semántica.
- **`transformation_evidence` schema libre** en C2.2.2 (schema fuerte queda para C2.2.4).
- **`transition_semantics` warning para keys desconocidas** (no error): preferencia "error" del usuario aplicaba SOLO a subkeys top-level.
- **Subkey desconocida top-level → ERROR**: alinea con preferencia explícita.
- **Lazy import en validator.py**: previene ciclo potencial.

---

### C2.2.3 — Health vector module (CERRADO 2026-05-08)

`aeth3r_core/tick/health.py` (módulo nuevo, puro). Formaliza la métrica de salud sistémica como vector de 7 componentes inmutable y bloquea estructuralmente cualquier helper de colapso a escalar.

| Atributo (short) | Clave canónica | Semántica | Carga? |
|---|---|---|---|
| `stability` | `health_stability` | estabilidad observada | no |
| `resilience` | `health_resilience` | absorción de perturbación | no |
| `recovery` | `health_recovery` | velocidad de retorno a baseline | no |
| `stress` | `health_stress` | carga sistémica acumulada | **sí** |
| `damage_reduction` | `health_damage_reduction` | reducción de daño vs baseline | no |
| `functional_improvement` | `health_functional_improvement` | mejora funcional vs baseline | no |
| `maintenance_cost` | `health_maintenance_cost` | coste continuo de operación | **sí** |

**Rango canónico:** `[0.0, 1.0]` para los 7 componentes (sin excepción en C2.2.3).

**API:**

| Símbolo | Tipo | Propósito |
|---|---|---|
| `HealthVector` | `@dataclass(frozen=True)` | 7 atributos float, validación en `__post_init__` |
| `HealthVectorValidationReport` | `@dataclass(frozen=True)` | `valid` + `errors` + `warnings` |
| `HealthVector.from_measurement(m)` | classmethod | Constructor estricto desde dict canónico |
| `HealthVector.to_measurement()` | método | Round-trip a dict con 7 claves `health_*` |
| `available_components(m)` | función | Claves canónicas presentes (orden canónico) |
| `missing_components(m)` | función | Claves canónicas ausentes |
| `is_complete_health_vector(m)` | función | True ⇔ las 7 presentes |
| `validate_health_vector(m, strict=False)` | función | Report estructurado sin construir el vector |
| `LOAD_COMPONENTS` | `frozenset` | `{"stress", "maintenance_cost"}` — NO se invierten |
| `FORBIDDEN_AGGREGATION_HELPERS` | `tuple[str, ...]` | 8 nombres bloqueados estructuralmente |

**Anti-Goodhart estructural:** el módulo NO ofrece `health_score`, `overall_health`, `average_health`, `mean_health`, `sum_health`, `aggregate_health`, `compose_health_metric`, `health_metric_scalar`. Tests (`TestAntiGoodhartGuard`) verifican que ninguno existe en el módulo NI como atributo del `HealthVector`. Si alguien intenta añadir un colapso a escalar, los tests rompen estructuralmente.

**Reglas de validación (constructor estricto):**
- componente ausente → `ValueError(missing_health_components: ...)`.
- componente no numérico → `ValueError(component_not_numeric:health_<k>: ...)`.
- componente fuera de rango → `ValueError(component_out_of_range:health_<k>=...)`.
- `bool` rechazado (salud no es booleano).
- `health_metric` escalar en el dict → `ValueError(forbidden_scalar_health_metric)`.

**Reglas de `validate_health_vector`:**
- `strict=False` (default): faltantes → warning `incomplete_health_vector:<k>`.
- `strict=True`: faltantes → error `missing_health_component:<k>`.
- Siempre error: `forbidden_scalar_health_metric`, `component_not_numeric`, `component_out_of_range`.
- Siempre warning: `non_canonical_health_component:<k>` (claves `health_*` que no están en el catálogo, ej: `health_imaginary_axis`).

**Hardening post code-review:** `_validate_value` filtra `math.isfinite()` ANTES del check de rango. Sin esto, `float("nan") < 0 or float("nan") > 1` evalúa `False` (toda comparación contra NaN es falsa por IEEE 754), burlando la garantía "componentes en `[0, 1]`" del módulo. Mismo razonamiento para `+inf` y `-inf`. Mensaje de error nuevo: `component_not_finite:health_<k>=<repr>`.

**Cobertura (49 tests = 42 funcionales + 7 hardening):**
- Import hygiene (no Flask/DB/sockets/numpy; AST-audit).
- Frozen dataclasses no mutables.
- Round-trip serialización exacto.
- Strict construction errors (missing/non-numeric/out-of-range/bool/scalar).
- Validation report en ambos modos (strict y tolerant).
- Helpers funcionales en orden canónico, robustos a no-mapping.
- Anti-Goodhart guard (forbidden helpers + métodos).
- Constants alineados con catálogo C2.2.1.
- Validator NO muta input (deepcopy snapshot).
- Load components preservados sin inversión.

**Decisiones aplicadas:**
- **NO `merge`** entre vectores: semántica diferida a C2.4+.
- **Todos los componentes en `[0,1]`**: sin excepción en C2.2.3.
- **`bool` rechazado** explícitamente (sería aceptado por `numbers.Real` por subtipado, pero salud no es binaria).
- **NO integración con `__measurement_structured__`**: queda para C2.2.2 (canonización de la convención).

**Relación con validator C2.2.5:** validator ya prohíbe `health_metric` escalar y warna no-canónicos. C2.2.3 NO modifica validator; ofrece la semántica del vector. Integración profunda (validator consumiendo `validate_health_vector` directamente) queda para C2.9.

---

### C2.2.5 — Validator scalar enforcement (CERRADO 2026-05-08)

`aeth3r_core/tick/validator.py` ganó dos checks nuevos consumiendo directamente el catálogo C2.2.1:

| Check | Regla | Severidad | Mensaje |
|---|---|---|---|
| `_check_measurement_canon` | `health_metric` escalar prohibido | **ERROR** | `forbidden_scalar_health_metric` |
| `_check_measurement_canon` | clave no canónica genérica | warning | `non_canonical_measurement_key:<k>` |
| `_check_measurement_canon` | clave `health_*` no en vector canon | warning | `non_canonical_health_component:<k>` |
| `_check_measurement_canon` | falta `physical_cost_*` | warning | `missing_physical_cost_measurement` |
| `_check_measurement_structured` | `__measurement_structured__` no-dict | error | `measurement_structured_not_dict` |
| `_check_measurement_structured` | structured vacío | error | `measurement_structured_empty` |
| `_check_measurement_structured` | `transformation_evidence` no-dict | error | `transformation_evidence_not_dict` |
| `_check_measurement_structured` | `health_metric` numérico DENTRO del structured | error | `health_metric_structured_not_dict` |
| `_check_measurement_structured` | clave `health_metric` dict con componente desconocido | warning | `structured_health_unknown_component:<k>` |

**Hardening post code-review:** `_check_measurement_canon` filtra a `str_keys` antes de invocar `unknown_measurement_keys` y `startswith`. Sin este filtrado, `measurement={1: 2.0, "x": 1.0}` (mezcla `int` + `str`) reventaba `sorted()` del helper del catálogo y `startswith()` del check de costo físico. La invariante de `measurement` con claves string sigue siendo responsabilidad de `_check_measurement` (error `measurement_key_not_string`); estos checks de canon NO deben colapsar antes de poder reportarlo.

**Propiedades verificadas (26 tests):**
- Validator NO duplica catálogo (importa `HEALTH_VECTOR_KEYS`, `is_canonical_measurement_key`, `unknown_measurement_keys`).
- Validator NO muta `measurement` ni `state_delta`.
- Validator sigue puro (no Flask/DB/sockets/numpy).
- Wallet/Kronos/TrinityFuga (con `__branch_events__`) siguen validando.

**Por qué `forbidden_scalar_health_metric` es la única regla dura:** anti-Goodhart C2.2.3. Permitir `health_metric` escalar único permitiría a un adapter optimizar contra UN número y oscurecer el resto del vector. Las demás reglas son tolerantes para no romper adapters C1 retroactivamente — endurecimiento queda para C2.9 forensic pass.

---

### C2.2.1 — Catálogo de claves canónicas (CERRADO 2026-05-08)

`aeth3r_core/tick/measurement.py` (módulo puro). 29 claves canónicas en 6 grupos:

| Grupo | Claves | Propósito |
|---|---|---|
| `physical` | `physical_cost_kwh`, `physical_cost_compute_ms`, `physical_cost_memory_mb`, `physical_cost_io_ops` | coste físico por tick |
| `economic` | `economic_value_delta`, `economic_liquidity_delta`, `economic_settlement_value`, `economic_risk_delta` | delta económico observable |
| `health` | 7 claves = `HEALTH_VECTOR_KEYS` (stability/resilience/recovery/stress/damage_reduction/functional_improvement/maintenance_cost) | salud sistémica descompuesta |
| `transformation` | `transformation_score`, `circularity_score`, `auditability_score`, `evidence_quality` | scores composite ∈[0,1] |
| `transition` | `tick`, `total_ticks`, `phase_progress`, `duration_ms` | métricas de transición |
| `network` | `peer_count`, `contract_count`, `network_health_score`, `avg_trust`, `diversity`, `cohesion` | métricas de red/sistema |

Helpers puros: `is_canonical_measurement_key`, `measurement_group`, `unknown_measurement_keys`, `has_health_vector_component`.

**Reglas absolutas verificadas por tests (22):**
- Módulo puro (no numpy, flask, DB, adapters).
- Protocol C1 NO tocado.
- `health_metric` escalar único NO es canónica (anti-Goodhart C2.2.3).
- snake_case obligatorio.
- Sin duplicados entre grupos.

Enforcement (al menos una clave `physical_cost_*`, warnings por no-canónicas) se difiere a **C2.2.5** Validator integration.

---

### C2 — `/api/tick/<source>` como interfaz común
- Nuevo endpoint único `POST /api/tick/<source>` que:
  - Resuelve `<source>` contra un registry de adapters.
  - Construye `TickContext` desde el request.
  - Invoca `adapter.tick(ctx)` y devuelve `TickResult`.
- **Endpoints legacy siguen vivos en paralelo**, ambos delegan al mismo adapter internamente.
- Frontend puede elegir cuál llamar.

### C3 — Unified scheduler opcional
- `aeth3r_core/tick/scheduler.py` con `UnifiedScheduler.run_cycle(sources: List[str], dry_run=False)`.
- Permite ejecutar varios ticks en orden explícito, recolectar todos los `TickResult`, calcular agregados, ejecutar en `dry_run` para previsualizar.
- **Opcional, off por defecto** (system invariant del proyecto).

### C4 — Deprecación de endpoints legacy
- Solo después de que C2 lleve ≥ N sesiones estable y el frontend migre.
- Cada endpoint legacy se marca `@deprecated` con header HTTP de aviso, y eventualmente devuelve `410 Gone` con redirect a `/api/tick/<source>`.
- Cualquier consumidor externo (scripts, integraciones del usuario) debe ser auditado primero.

---

## 8. Lo que C0 NO hace

- ❌ No implementa ningún adapter.
- ❌ No crea endpoints nuevos.
- ❌ No modifica ningún tick existente.
- ❌ No elimina endpoints legacy.
- ❌ No fuerza una taxonomía cerrada de dimensiones.
- ❌ No corrige el método HTTP de `kronos` (sigue `GET` que muta — corrección propuesta para C2).

---

## 9. Decisión que C1 dependerá de

Antes de C1 hay que decidir UNA cosa:

**¿`TickSource` Protocol vive en `aeth3r_core/` o en `server/`?**

- `aeth3r_core/tick/protocol.py`: lo trata como contrato ontológico fundamental (núcleo irreductible).
- `server/tick/protocol.py`: lo trata como contrato de transporte HTTP/orquestación.

Recomendación inicial (no vinculante): `aeth3r_core/tick/protocol.py`. Razón: la **transición de fase observable** es noción ontológica, no de transporte. El Protocol es ley algebraica del sistema, igual que `NodePacket` o `Radikal`.

---

## 10. Pointers

- `docs/COMPRESSION_AUDIT.md` — inventario forense general (Fase A).
- `replit.md` §Gotchas — convenciones existentes que no se violan en C0-C4.
- `aeth3r_core/node_packet.py` — modelo de referencia de "contrato frozen + payload semántico" que `TickContext`/`TickResult` imitan.
- `tests/test_compression_invariants.py` — patrón de regresiones que C1 debe seguir.

---

# Fase C2 — Coordinación operacional

C1 unificó representación. C2 unifica coordinación. El sistema deja de preguntar "cómo describo una transición" y empieza a preguntar "cómo coordino transiciones heterogéneas sin destruir soberanía, causalidad parcial ni auditabilidad".

**El scheduler no es reloj.** Es mediador de transiciones soberanas parcialmente compatibles.

## §C2.0 — TickRegistry

**Estado:** CERRADO. Suite **558/558 OK** (516 base + 42 nuevos).

### Artefactos

- `aeth3r_core/tick/registry.py` — clase `TickRegistry` thread-safe + `RegistrySnapshot` frozen + `validate_source_contract()` opt-in + `audit_identity_drift()` + `default_registry()` lazy NO auto-popula.
- `tests/test_tick_registry.py` — 42 tests (basics, duplicates, not-found con lista forensic, protocol enforcement, find_by, list isolation, thread-safety 100h+20h, default registry, import hygiene con AST-audit, snapshot, identity drift, contract validation, sanity con WalletTickAdapter real).

### Decisiones cerradas

1. **Sin singleton mágico oculto.** `default_registry()` es opt-in, lazy, NO auto-popula con los 11 adapters de C1. La carga es responsabilidad explícita del caller. Esto preserva soberanía local + evita imports pesados.
2. **`isinstance(source, TickSource)`** con Protocol `runtime_checkable` para enforcement básico en `register()`. Cubre presencia de atributos/métodos. Para enforcement de firmas existe `validate_source_contract()` opt-in (NO se llama desde register para preservar flexibilidad).
3. **Errores tipados forensic-honest.** 4 clases: `RegistryError` (base), `DuplicateSourceError`, `SourceNotFoundError` (incluye lista de nombres disponibles en el mensaje), `InvalidSourceError`. Levantar > devolver `None` silencioso.
4. **`list_sources()`/`list_names()` devuelven copias.** Mutación externa NO afecta al registry.
5. **Thread-safe con `RLock`.** Bajo costo, prepara hot-swap controlado y concurrencia futura del scheduler.
6. **`snapshot()` inmutable** (preparación C2.3). Devuelve `RegistrySnapshot` frozen con `entries: Tuple[Tuple[str, TickSource], ...]` + `registered_names`. Caveat: NO congela estado interno de cada adapter (eso es responsabilidad del adapter), solo membership y orden.
7. **Identity binding.** `register()` congela `source.name` como clave del dict. Si el adapter muta `source.name` post-register, la clave NO cambia. `audit_identity_drift()` detecta el drift (forensic-honesty: el scheduler observa contratos rotos, no los enmascara).
8. **`validate_source_contract()` opt-in.** Inspecciona signaturas con `inspect.signature` para detectar adapters estructuralmente compatibles pero semánticamente rotos (arity errónea, tipos mal). NO se fuerza desde `register()` — el caller decide cuándo aplicarlo (ej: en C2.3 al cargar el scheduler).

### API mínima

```python
TickRegistry()
  .register(source: TickSource) -> None
  .unregister(name: str) -> TickSource
  .clear() -> None
  .get(name: str) -> TickSource
  .has(name: str) -> bool
  .list_sources() -> List[TickSource]
  .list_names() -> List[str]
  .find_by(*, name=None, dimension=None,
           deterministic=None, is_observer=None) -> List[TickSource]
  .find_by_dimension(dimension: str) -> List[TickSource]
  .find_deterministic() -> List[TickSource]
  .find_observers() -> List[TickSource]
  .snapshot() -> RegistrySnapshot
  .audit_identity_drift() -> List[Dict[str, str]]

default_registry() -> TickRegistry  # lazy, NO auto-popula
reset_default_registry() -> None     # solo tests

validate_source_contract(source) -> List[str]  # opt-in
```

### Import hygiene

El módulo `aeth3r_core/tick/registry.py` importa solo: `__future__`, `inspect`, `threading`, `dataclasses`, `typing`, `aeth3r_core.tick.protocol`. **Cero Flask, cero DB, cero sockets, cero numpy, cero adapters.** Verificado con AST-audit en `test_registry_module_source_only_imports_protocol_and_stdlib`.

### Code review aplicado

PASS con 3 hardenings de alto impacto (todos aplicados en esta entrega):

1. ✅ `validate_source_contract()` opcional con `inspect.signature`.
2. ✅ `snapshot()` inmutable para planificación determinista del scheduler C2.3.
3. ✅ Identity binding via `_registered_names` + `audit_identity_drift()` para detectar drift de `source.name`.

### Lo que C2.0 NO hace

- ❌ NO ejecuta ticks (eso es C2.3 scheduler).
- ❌ NO valida `TickResult` (eso es C2.1 validator).
- ❌ NO crea endpoints (eso es C2.5 `/api/tick/<source>`).
- ❌ NO emite eventos a ningún bus (si C2.3 lo necesita, se añade allí).
- ❌ NO impone orden, prioridad ni causalidad (eso es C2.4 causal trace).
- ❌ NO auto-popula con adapters C1.

### Próximo paso

**C2.1 — TickResult Validator.** Formalizar invariantes hoy solo documentadas (observer invariant, phase domain invariant, deterministic invariant, side_effect invariant, branch invariant). Crear `aeth3r_core/tick/validator.py` + `tests/test_tick_validator.py`. NO modificar tests C1.

---

## §C2.X — Filosofía Operacional del Scheduler

**Sección fundacional. Manifiesto previo a C2.1. NO es sub-paso del roadmap.**

Esta sección existe porque el momento exacto en que el sistema añade `validator + scheduler + trace + policy` es el momento exacto en que empieza a derivar —naturalmente, sin mala fe— hacia un **kernel-dios centralizado**. Detectarlo AHORA, antes de escribir el validator, es el momento correcto.

### Lo que el scheduler NO es

El scheduler de C2 **no es y nunca será**:

1. **Autoridad temporal.** No define "el tiempo". No decide cuándo es "ahora". No impone fase global. Cada `TickSource` tiene su propio dominio temporal y el scheduler solo coordina transiciones, NO sincroniza relojes.
2. **Autoridad semántica.** No interpreta qué significa una transición. No decide qué `dimension` es "más real" que otra. No normaliza vocabulario de adapters. Validator declara forma, NO contenido.
3. **Autoridad causal absoluta.** Registra causalidad observada e inferida, pero acepta `causal_confidence < 1.0`. No fabrica relaciones causales por elegancia. Si la evidencia no permite afirmar A→B, no se afirma (forensic-honesty extendida a causalidad).
4. **Fuente de verdad.** Los adapters son fuente de verdad sobre su propio dominio. El scheduler observa, coordina y registra — no reinterpreta. `measurement` sigue siendo telemetría; nunca se vuelve control.
5. **Árbitro ontológico total.** No clasifica qué transiciones son "válidas en sí mismas". Solo declara si una transición cumple el contrato del Protocol. La validez ontológica vive en el adapter y su semántica de dominio.

### Lo que el scheduler SÍ es

1. **Coordinador de transiciones** — selecciona qué source ejecuta y cuándo, según política explícita.
2. **Validador parcial** — aplica invariantes contractuales (forma, no fondo).
3. **Registrador de causalidad observada** — declara explícitamente qué es observado, qué es inferido, qué es incierto.
4. **Mediador de soberanía** — preserva la autoridad local de cada adapter sobre su dominio.
5. **Auditor de coherencia** — detecta contradicciones entre invariantes, drift de identidad, mutaciones ocultas, falsos positivos.

### Test de no-deriva

Antes de añadir cualquier capacidad nueva al scheduler, validator, trace o policy, preguntar:

> ¿Esta capacidad reduce la soberanía local de algún adapter? ¿Sustituye una decisión que pertenecía al adapter? ¿Convierte telemetría en control? ¿Asume causalidad sin evidencia?

Si la respuesta a cualquiera es **sí**, la capacidad NO entra. Se reformula o se deja fuera.

---

## §C2.Y — Seis capas transversales del C2 expandido

Las capas transversales NO son sub-pasos secuenciales. Son dimensiones que cada uno de los 10 sub-pasos del roadmap (C2.1...C2.10) debe tocar explícitamente, declarando cobertura o ausencia justificada.

### 1. Meta-invariantes (transversal a C2.1, C2.3, C2.9)

No basta validar resultados. Hay que validar que las invariantes **no se contradicen entre sí**:

- Que `deterministic=True ∧ is_observer=True` no produzca conflicto lógico (un observador determinista que muta sería contradictorio).
- Que las reglas del scheduler no anulen soberanía local declarada por un adapter.
- Que `measurement` no derive accidentalmente en señal de control (auditar uso de measurement en policy/scheduler).
- Que las invariantes nuevas no rompan invariantes C1 existentes.

Artefacto sugerido: `tests/test_meta_invariants.py` con cross-checks entre invariantes.

### 2. Causalidad parcial explícita (transversal a C2.4, C2.7)

Hoy `branch_events` y correlation_id son binarios (existe o no). C2 expandido debe modelar:

- `causal_confidence: float ∈ [0, 1]` — qué tan fuerte es la inferencia.
- `causal_ambiguity: List[str]` — qué interpretaciones causales alternativas son compatibles con la evidencia.
- `causal_shadow: List[str]` — efectos observados que no pueden atribuirse a ninguna causa registrada.
- `causal_divergence: bool` — la transición produjo bifurcación de líneas causales (relacionado con `__branch_events__`).

NO blockchain. NO event sourcing total. Solo honestidad sobre qué se observa vs. qué se infiere.

### 3. Semántica de transición (transversal a C2.1, C2.4, C2.5)

`TickResult` actual no clasifica qué *tipo* de transición ocurrió. Falta taxonomía mínima:

- `STABILIZING` — transición que reduce desorden o reafirma estado.
- `DESTABILIZING` — transición que aumenta entropía o riesgo.
- `GENERATIVE` — transición que crea nueva estructura/entidad.
- `DESTRUCTIVE` — transición que elimina estructura/entidad.
- `REFLECTIVE` — transición que solo observa (overlap con `is_observer=True`, pero distinta: refleja sobre el propio sistema).
- `RECURSIVE` — transición que dispara nueva transición del mismo source.

Campo opcional `transition_kind: Optional[Set[str]]` en `TickResult` (un mismo tick puede ser GENERATIVE+DESTABILIZING simultáneamente).

### 4. Policy layer (nuevo módulo: `aeth3r_core/tick/policy.py`)

El scheduler coordina ejecución. La **policy** declara reglas explícitas sobre QUÉ coordinar y CÓMO. Mínimo:

- **Política de prioridad** — qué source corre primero cuando hay batch.
- **Política de riesgo** — qué hacer si un source declara `transition_kind={DESTABILIZING}` con `causal_confidence < 0.5`.
- **Política de soberanía** — cuándo el scheduler puede negarse a ejecutar un source (nunca por contenido — solo por contrato roto).
- **Política de interrupción** — cómo abortar un batch si un source falla irrecuperablemente.

Crítico: **la policy es declarativa, NO algorítmica**. Define reglas, no implementa el scheduling. El scheduler las consume.

### 5. Failure topology (transversal a C2.3, C2.4, C2.8, C2.9)

Hoy errores son `List[str]` en `ValidationReport`. Falta modelar fallo como **topología**, no como excepción:

- **Propagación** — qué fallos se contagian a otros sources del batch.
- **Aislamiento** — qué fallos quedan contenidos en un solo source.
- **Degradación** — fallo parcial donde el source produce TickResult válido pero con `partial=True`.
- **Colapso parcial** — N de M sources en un batch fallan; el resto sigue.
- **Recuperación** — política de reintento, dry-run primero, rollback si soportado.

Artefacto sugerido: `aeth3r_core/tick/failure.py` con `FailureMode` enum + `FailureGraph` (qué fallo causó cuál).

### 6. Economía computacional (transversal a TODO)

Tesis fundacional: **computar cuesta ontológicamente.** C2 debe medir:

- `transition_cost` — costo de ejecutar un tick (CPU, memoria, side effects).
- `causal_cost` — costo de mantener trace causal (storage, lookup).
- `coordination_cost` — costo de scheduler (overhead de validation + policy).
- `observation_cost` — costo de observabilidad (un observer puro no es gratis).
- `persistence_cost` — costo de side effects persistidos vs. efímeros.

NO es benchmarking. Es **declaración explícita** de costo por adapter, agregable por scheduler. Permite que policy decida con información de costo (ej: "no ejecutar batch si coordination_cost > sum(transition_cost)").

Campo sugerido en `TickResult`: `cost: Optional[Dict[str, float]]` — claves canónicas pero valores libres por dominio.

---

## §C2.Z — Roadmap C2 reordenado (cumple C2.X + C2.Y)

El orden secuencial original (C2.0...C2.10) sigue válido. Cada sub-paso ahora debe declarar **cobertura de las 6 capas transversales** y **respeto al manifiesto C2.X** en su sección de cierre.

| Sub-paso | Estado | Capas transversales obligatorias |
|----------|--------|-----------------------------------|
| C2.0 Registry | ✅ CERRADO | (preliminar — capas se aplican desde C2.1) |
| C2.1 Validator | siguiente | Meta-invariantes, Semántica de transición |
| C2.2 Measurement canon | pendiente | Economía computacional (claves de costo canónicas) |
| C2.3 Scheduler | **SPEC borrador** (`docs/C2_3_SPEC.md`, C2.3-Φ-001) | Meta-invariantes (✅ §3.3), Failure topology (✅ §6), Economía (⚠️ CostLedger mínimo simbólico) + Recovery Anchor experimental RCA-Core-1 §5 (axioma fundacional usuario 2026-05-08: *"derecho a un 0 absoluto"*). Pendiente: 8 decisiones del usuario §11. |
| C2.4 Causal trace | pendiente | Causalidad parcial explícita, Semántica, Failure |
| C2.5 Endpoint `/api/tick/<source>` | pendiente | Failure topology (códigos HTTP por modo de fallo) |
| C2.6 `branch_events` promotion | pendiente | Causalidad parcial (relación con `causal_divergence`) |
| C2.7 Observer/Mutator review | pendiente | Meta-invariantes, Causalidad |
| C2.8 Concurrency policy | pendiente | Failure topology, Policy layer |
| C2.9 Forensic Integrity Pass | pendiente | TODAS las 6 capas (auditoría cruzada) |
| C2.10 Cierre formal | pendiente | Declaración explícita de cobertura/deuda por capa |

**Sub-paso nuevo añadido:**

| C2.4.5 Policy layer | pendiente | Policy layer (módulo nuevo `aeth3r_core/tick/policy.py`) |

Va entre C2.4 (causal trace) y C2.5 (endpoint) porque el endpoint necesita una política de qué hacer ante fallo, y la policy necesita causal trace para decidir con información completa.

### Criterio de cierre actualizado para C2

C2 NO se cierra solo con "scheduler funcional + validator + trace + endpoint". Se cierra cuando además:

1. Cada capa transversal tiene cobertura declarada o ausencia justificada por sub-paso.
2. El manifiesto C2.X se ha aplicado como test (no solo como prosa) — al menos un test por scheduler/validator/trace que verifique no-deriva (ej: test que falla si scheduler intenta sobreescribir un campo declarado por adapter).
3. La forensic-honesty se extendió a causalidad: cero `causal_confidence` mentirosos, cero `causal_shadow` ocultos.
4. Existe `economic_baseline.json` con costos declarados por adapter (telemetría, no SLA).

Hasta entonces, C2 está **operativo pero no cerrado**.

---

## §C2.1 — TickResult Validator

**Estado:** CERRADO. Suite **616/616 OK** (558 base C2.0 + 58 nuevos = 54 originales + 4 hardening). Cero regresiones.

### Artefactos

- `aeth3r_core/tick/validator.py` — módulo puro, ~290 líneas.
- `tests/test_tick_validator.py` — 58 tests cubriendo 9 invariantes + meta-invariantes + 3 adapters reales.
- Hardening adicional post-code-review: regex word-boundary + tests de comportamiento diferido.

### Qué valida

Las 9 invariantes obligatorias del contrato:

1. **Source identity** — `result.source == source.name` (error si no).
2. **Observer invariant** — `is_observer=True ⇒ state_delta=={} ∧ side_effects==[]` (error si viola).
3. **Mutator honesty** — mutador silencioso (sin delta/effect/warning) → warning, no error.
4. **Side-effect verbs canónicos** — verbo no canónico → error; formato roto → error; **target sin punto → warning** (decisión documentada abajo).
5. **Phase domain** — ambos `None` o ambos `str` ok; mixto → warning; tipo no esperado → error.
6. **Branch events experimental** — si `state_delta["__branch_events__"]` existe: list de dicts con `type`. JSON-serialization profunda diferida a C2.4.
7. **Measurement** — debe ser dict; valores no numéricos → warning (no error: telemetría tolerante hasta C2.2). `bool` aceptado como numérico, `complex` rechazado.
8. **Determinism cross-check** — bidireccional: declaración del source vs declaración del result vs warnings con tokens de no-determinismo (regex word-boundary, NO substring).
9. **Required trace fields** — `tick_id` no vacío, `duration_ms >= 0`, `correlation_id` None o str, `errors`/`warnings` listas/tuplas de strings, `events` lista, `state_delta` dict.

### Qué NO valida (intencional)

- **NO ejecuta** `source.tick()`. NO se acerca a la operación real.
- **NO interpreta semántica** del contenido de `state_delta`/`measurement`. Solo forma.
- **NO compara timestamps** entre ticks (no es autoridad temporal).
- **NO infiere causalidad** (eso es C2.4 causal trace).
- **NO impone enum global** de `phase` (cada source declara su dominio).
- **NO valida JSON-serialization profunda** de `__branch_events__` (diferido a C2.4; payload con `set`/`datetime`/`callable` PASA hoy — documentado en 2 tests explícitos).
- **NO clasifica `transition_kind`** (taxonomía STABILIZING/DESTABILIZING/... diferida; requeriría tocar Protocol y se decidió no en C2.1).
- **NO mide su propio costo** (Economía computacional diferida).

### Decisión clave: side-effect target sin namespace

Inventario forense de C1: 8 verbos canónicos en uso real, todos con formato `verb: namespace.resource` con punto, EXCEPTO 2 casos del wallet:

- `triggered: klein_spillover`
- `triggered: _crystallize_epoch`

**Decisión C2.1:** target sin punto → warning `non_namespaced_target`, NO error. Razón:
- Forensic-honesty: declarar la inconsistencia sin romper adapters reales.
- Endurecer a error es trabajo de C2.9 forensic pass cuando todos los adapters estén normalizados.

**Gate de cierre C2.9 (compromiso explícito):** antes de cerrar C2, este warning debe escalarse a error y los 2 casos del wallet deben normalizarse a `triggered: wallet.klein_spillover` y `triggered: wallet.crystallize_epoch` (o equivalente). Si no se normalizan, C2 NO cierra. Esto evita que `non_namespaced_target` quede en deuda perpetua.

### Cumplimiento del manifiesto C2.X

| NO del scheduler | Cumplimiento |
|---|---|
| NO autoridad temporal | ✅ Validator no compara timestamps entre ticks. |
| NO autoridad semántica | ✅ Solo valida forma; contenido de state_delta/measurement opaco. |
| NO autoridad causal absoluta | ✅ No infiere causalidad. |
| NO fuente de verdad | ✅ Adapter sigue siendo fuente. Validator solo declara conformidad. |
| NO árbitro ontológico total | ✅ Solo aplica invariantes contractuales del Protocol + canon C1. |

**Test de no-deriva aplicado:** ¿reduce soberanía local? No (adapter decide qué emitir, validator solo verifica forma). ¿Sustituye decisión del adapter? No. ¿Convierte telemetría en control? No (`measurement` no-numérico es warning, no error — telemetría sigue siendo opcional). ¿Asume causalidad sin evidencia? No.

### Cobertura de capas transversales C2.Y

| Capa | Cobertura | Detalle |
|---|---|---|
| Meta-invariantes | ✅ | Cross-checks observer/deterministic en `_check_observer_invariant` y `_check_determinism`. |
| Semántica de transición | 🟡 parcial | Verbos canónicos clasifican el tipo de side effect (mutated/appended/triggered/...). Taxonomía completa de `transition_kind` diferida (requeriría tocar Protocol). |
| Causalidad parcial explícita | ❌ diferida | C2.4 causal trace. |
| Policy layer | ❌ diferida | C2.4.5 nuevo módulo `policy.py`. |
| Failure topology | ❌ diferida | `errors` sigue siendo `tuple[str, ...]` plano. C2.8 modela topología. |
| Economía computacional | ❌ diferida | Validator no mide su overhead. C2.9 si hace falta. |

Las ausencias están **declaradas explícitamente en el docstring del módulo**, no ocultas.

### Hardenings aplicados post code-review

1. **Determinism matcher con word-boundary** (`re.compile(r"\b(...)\b")`). Antes: substring `"time"` causaba falso positivo en `"tick_time_recorded"`. Ahora: regex requiere palabra completa. Tokens actualizados: `random, nondeterministic, non_deterministic, stochastic, entropy, wall_clock, timestamp_dependency`. Quitamos `time` solo (demasiado genérico) — lo cubre `wall_clock`/`timestamp_dependency` específicamente.
2. **Tests de comportamiento diferido** explícitos: `test_branch_events_non_json_payload_documented_as_passing` y `test_branch_events_callable_payload_documented_as_passing` documentan que C2.1 NO valida JSON-serialization profunda. Si el día de mañana se endurece, estos tests fallarán y la deuda será visible.
3. **Gate explícito para `non_namespaced_target`** documentado arriba como criterio de cierre C2.9.

### Restricciones cumplidas

- NO toqué `protocol.py`.
- NO modifiqué adapters C1.
- NO modifiqué `registry.py` C2.0.
- NO toqué endpoints.
- NO existe scheduler todavía (queda para C2.3).

### Próximo paso

**C2.2 — Measurement canonicalization.** Convenciones mínimas (`tick`, `total_ticks`, `phase_progress`, `energy`, `vitality`, etc.) sin renombrar adapters retroactivamente. Cobertura obligatoria de **Economía computacional** (claves de costo canónicas: `transition_cost`, `coordination_cost`, `observation_cost`).
