"""
aeth3r_core.tick.protocol — TickSource Protocol + dataclasses canónicas
========================================================================

Implementa el contrato I/O común que toda fuente de tick debe satisfacer
para entrar al UnifiedTick. Spec autorizada: docs/UNIFIED_TICK_SPEC.md §3-§5.

Principio rector (spec §0):
    Unificar INTERFAZ ≠ unificar SIGNIFICADO.

Cada `TickSource` declara su `dimension` propia y la mantiene observable en
`TickResult.measurement`. El protocolo NO aplasta la semántica
económico-relacional; sólo provee un contrato común para scheduler,
trazabilidad y dry-run.

Decisiones de diseño tomadas en C1.0 (que el spec C0 dejaba abiertas):

1. **`measurement: Dict[str, float]`** se mantiene escalar (no se relaja
   a `Dict[str, Any]`). Razón: preservar el carácter métrico del campo.
   Las estructuras relacionales (grafos de `vortex`, lista de esferas
   de `trinity-fuga`) viven en `state_delta` o `events`, no en
   `measurement`. Si en C2 algún adapter requiere agregados estructurales
   reproducibles, considerar `measurement_structured` aparte.

2. **`TickSource` se decora con `@runtime_checkable`** para permitir
   `isinstance(adapter, TickSource)` en tests de contrato C1.1. Coste:
   el check es estructural laxo (no valida firmas de método), pero es
   suficiente para detectar adapters mal construidos en CI.

3. **`TickResult.timestamp` usa `datetime.now(timezone.utc)`** vía
   `default_factory`. Cada instancia tiene su propio timestamp, NO se
   comparte el momento del módulo.

4. **`TickContext.tick_id` y `correlation_id` son strings** (no UUID
   tipado) para no forzar dependencia. La generación con `uuid.uuid4().hex`
   queda a cargo del scheduler en C2.

5. **`frozen=True` es inmutabilidad SUPERFICIAL.** Los dataclasses
   bloquean reasignación de atributos top-level (`ctx.tick_id = "x"`
   levanta `FrozenInstanceError`), pero los `dict` y `list` internos
   (`ctx.inputs`, `result.events`, `result.measurement`, etc.) siguen
   siendo mutables: `ctx.inputs["k"] = 1` SÍ funciona. Esto es Python
   estándar, no un bug. Implicaciones para C1.1 (adapters) y C2
   (scheduler):
   - Un `TickSource.tick()` NO debe escribir en `ctx.inputs` aunque
     pueda hacerlo técnicamente. La regla de no contaminar el contexto
     es **convención, no enforcement**.
   - Para garantía de inmutabilidad real en C2, el scheduler puede
     congelar dicts/lists con `types.MappingProxyType` antes de pasar
     el contexto. Decisión deferida hasta detectar caso real de
     contaminación.

NO importa Flask, NodePacket, ni nada del runtime. Es álgebra pura del
contrato. Eso permite que viva en `aeth3r_core/` (capa ontológica), igual
que `radikal_algebra.py` y `node_packet.py`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Protocol, runtime_checkable


@dataclass(frozen=True)
class TickContext:
    """
    Contexto inmutable que el scheduler pasa a cada `TickSource.tick()`.

    Frozen por diseño: viaja entre capas y NO debe ser mutado por ningún
    TickSource (eso contaminaría al siguiente tick de la misma cadena).

    Campos:
        tick_id:        UUID hex único por invocación (NO por source).
                        Generado por el scheduler en C2.
        timestamp:      ISO UTC del momento de invocación.
        source:         nombre del TickSource invocado (eco de
                        `TickSource.name`).
        phase:          fase global del scheduler si existe; `None` para
                        ticks sin fase global declarada.
        energy_budget:  presupuesto opcional de energía (vortex, nexus
                        lo usan para gating).
        correlation_id: agrupa varios ticks bajo un mismo evento upstream
                        (ej. un heartbeat con sus 9 sub-pulsos).
        dry_run:        si True, el TickSource NO debe mutar estado.
                        Sólo simula y devuelve `TickResult` con
                        `state_delta`/`events`/`measurement` previsibles.
        inputs:         parámetros específicos del source. NO se forza
                        shape común; cada TickSource sabe leer sus
                        propios inputs (`compassion_factor`, `memory_usage`,
                        `ticks`, etc.).
    """

    tick_id: str
    timestamp: datetime
    source: str
    phase: Optional[str] = None
    energy_budget: Optional[float] = None
    correlation_id: Optional[str] = None
    dry_run: bool = False
    inputs: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TickResult:
    """
    Resultado canónico devuelto por todo `TickSource.tick()`.

    Frozen por diseño: una vez emitido, el resultado es auditable y
    NO se reescribe. Para acumular varios ticks usar `List[TickResult]`,
    no mutación.

    Campos obligatorios:
        source:         nombre del TickSource que emitió el resultado.
        phase_before:   fase ANTES del tick (None si el source no
                        declara phase).
        phase_after:    fase DESPUÉS del tick (None si el source no
                        declara phase).
        state_delta:    SOLO los campos de estado que cambiaron en este
                        tick. NO el estado completo (eso es responsabilidad
                        de un `get_status()` separado). Permite auditoría
                        comprimible.

    Campos con default:
        events:         eventos generados durante el tick (CrystalEvent,
                        FugaEvent, ValueFlow creado, etc.). Cada evento
                        es un dict opaco al protocolo.
        warnings:       avisos no fatales acumulados durante el tick.
        errors:         errores que NO abortaron el tick pero deben
                        registrarse. Si el tick aborta, debe levantar
                        excepción, no devolver TickResult con `errors`.
        duration_ms:    duración medida del tick en milisegundos.
        deterministic:  si esta INVOCACIÓN concreta fue determinista.
                        Puede diferir de `TickSource.deterministic` si
                        el source declara determinismo pero la invocación
                        introdujo entropía (ej. timestamp en hash).

        tick_id:        eco del `TickContext.tick_id` para trazabilidad
                        scheduler ↔ source.
        correlation_id: eco del `TickContext.correlation_id`.
        timestamp:      momento de emisión del resultado (UTC). Cada
                        instancia tiene el suyo (NO compartido entre
                        ticks de un mismo batch).

        side_effects:   efectos secundarios DECLARADOS por el source.
                        Strings opacos al protocolo, ej:
                        `"wrote: time_crystal_vault"`,
                        `"emitted: socket.crystal_event"`,
                        `"persisted: ssb.credits"`.
                        Invariante #2 del spec C0 §6: ningún efecto
                        secundario sin declaración.

        measurement:    métricas escalares de la dimensión propia del
                        source. Preserva la semántica económico-relacional
                        que el TickSource declara (`pulse_delta`,
                        `harmonic_hz`, `sync_factor`, `phi_pulse`, etc.).
                        Estructuras complejas (grafos, listas) van a
                        `state_delta` o `events`, NO aquí.
    """

    source: str
    phase_before: Optional[str]
    phase_after: Optional[str]
    state_delta: Dict[str, Any]

    events: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    duration_ms: float = 0.0
    deterministic: bool = False

    tick_id: str = ""
    correlation_id: Optional[str] = None
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    side_effects: List[str] = field(default_factory=list)
    measurement: Dict[str, float] = field(default_factory=dict)


@runtime_checkable
class TickSource(Protocol):
    """
    Protocolo que toda fuente de tick debe satisfacer para entrar al
    UnifiedTick.

    NO obliga a unificar la SEMÁNTICA del tick — sólo el contrato I/O.
    Cada implementador conserva su dimensión propia (valor interno,
    resonancia armónica, coordinación de agentes, vitalidad sistémica,
    coherencia de memoria, tiempo formal, sincronía entre capas) en el
    campo `dimension` y en el shape del `state_delta` que devuelve.

    Atributos contractuales (declarados como class/instance attrs):
        name:           identificador del source. Ej: "wallet", "crystal",
                        "vortex", "nexus", "heartbeat", "trinity-fuga",
                        "reloj", "kronos", "modules-heartbeat",
                        "omega-heartbeat", "self-network".
        dimension:      qué mide. Strings sugeridos (NO enum cerrado):
                        "internal_value", "harmonic_resonance",
                        "agent_coordination", "system_vitality",
                        "memory_coherence", "formal_time", "layer_sync".
        deterministic:  contrato declarado. Si True, dos invocaciones
                        con el mismo `TickContext` deben dar el mismo
                        `TickResult` (modulo `tick_id` y `timestamp`).
                        Hoy sólo `crystal` y `wallet` califican.
        is_observer:    True si el source es READ-ONLY (no muta estado
                        propio ni externo). El scheduler puede tratarlos
                        diferenciado (no contar como mutación, ejecutar
                        en paralelo). Hoy ningún tick listado en spec §1
                        califica como observador puro — `kronos` parece
                        observador pero muta (anomalía REST documentada).

    Métodos:
        tick(ctx):              ejecuta una transición de fase. Recibe
                                `TickContext` inmutable. Devuelve
                                `TickResult` frozen.
        current_phase():        fase actual del source. `None` si no
                                declara fase explícita (`wallet`,
                                `modules/heartbeat`).
        supports_dry_run():     True si el source respeta `ctx.dry_run`.
                                Permite migración gradual: un source
                                puede entrar al protocolo sin dry-run
                                desde día 1, pero queda explícito.

    `@runtime_checkable` permite `isinstance(adapter, TickSource)` en
    tests de contrato. El check es estructural laxo (verifica presencia
    de atributos/métodos, no firmas).
    """

    name: str
    dimension: str
    deterministic: bool
    is_observer: bool

    def tick(self, ctx: TickContext) -> TickResult:
        ...

    def current_phase(self) -> Optional[str]:
        ...

    def supports_dry_run(self) -> bool:
        ...
