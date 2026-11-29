"""
KronosTickAdapter — envuelve `KronoSync.get_state()`.

**Anomalía estructural declarada (no escondida)**: el endpoint legacy
`GET /api/kronos/tick` parece lectura pero muta — `KronoSync.get_state()`
internamente llama `self.tick()` que incrementa `tick_count`,
`statistics`, recomputa `phi_pulse`, actualiza `phase` y `last_tick`.

Por §C1.1-C-A de `docs/UNIFIED_TICK_SPEC.md`:

- `is_observer = False` aunque el endpoint sea GET. Mentir sería
  romper el contrato.
- El adapter declara explícitamente las mutaciones reales en
  `side_effects`. La anomalía queda visible en cada `TickResult`,
  no oculta detrás del verbo HTTP.

La separación futura `KronosPhaseObserver` (lectura pura) vs
`KronosTickMutator` (avanza reloj) NO se implementa todavía
(pendiente C2 o más allá; requiere `peek()` o snapshot/restore en
`KronoSync`).

Dimensión: `formal_time_phase`. Por §0 de la spec, el tiempo formal
es UNA dimensión más entre las que mide el sistema, no LA dimensión
fundacional. Kronos NO es master clock.

NO modifica `aeth3r_core/L4_swarm/kronosync.py`. NO toca el endpoint
`/api/kronos/tick`.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


def _safe_float(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _phase_name(phase: Any) -> Optional[str]:
    """Extrae nombre del enum TemporalPhase. Defensivo si cambia el tipo."""
    if phase is None:
        return None
    name = getattr(phase, "name", None)
    if name is not None:
        return str(name)
    return str(phase)


def _quality_value(quality: Any) -> Optional[str]:
    if quality is None:
        return None
    val = getattr(quality, "value", None)
    if val is not None:
        return str(val)
    return str(quality)


def _snapshot_kronos(kronos: Any) -> Dict[str, Any]:
    """
    Snapshot de los atributos directamente lecturables del reloj
    SIN llamar `get_state()` (porque get_state muta). Usamos los
    atributos públicos que ya existen tras __init__.
    """
    stats = dict(getattr(kronos, "statistics", {}) or {})
    return {
        "tick_count": int(getattr(kronos, "tick_count", 0)),
        "phase": _phase_name(getattr(kronos, "phase", None)),
        "phi_pulse": _safe_float(getattr(kronos, "phi_pulse", 0.0)),
        "statistics": stats,
        "optimal_windows": int(stats.get("optimal_windows", 0)),
    }


def _build_state_delta(
    before_snap: Dict[str, Any],
    after_snap: Dict[str, Any],
    state_obj: Any,
) -> Dict[str, Any]:
    """
    Diff antes/después. Para campos solo presentes en `state_obj`
    (sync_factor, quality, cycle_position, time_dilation,
    optimal_for_exchange) reportamos `status_after` explícito (no hay
    `before` legible sin mutar el reloj).
    """
    delta: Dict[str, Any] = {}

    if before_snap["tick_count"] != after_snap["tick_count"]:
        delta["tick_count"] = {
            "before": before_snap["tick_count"],
            "after": after_snap["tick_count"],
        }
    if before_snap["phase"] != after_snap["phase"]:
        delta["phase"] = {
            "before": before_snap["phase"],
            "after": after_snap["phase"],
        }
    if before_snap["phi_pulse"] != after_snap["phi_pulse"]:
        delta["phi_pulse"] = {
            "before": before_snap["phi_pulse"],
            "after": after_snap["phi_pulse"],
        }

    # Campos solo derivables tras get_state(): expuestos como status_after
    # explícito (cumple la regla del spec §6: cuando no hay diff limpio,
    # exponer status_after en vez de inventar before).
    status_after: Dict[str, Any] = {}
    if state_obj is not None:
        sync_after = _safe_float(getattr(state_obj, "sync_factor", None))
        quality_after = _quality_value(getattr(state_obj, "quality", None))
        cycle_after = getattr(state_obj, "cycle_position", None)
        dilation_after = _safe_float(getattr(state_obj, "time_dilation", None))
        optimal_after = getattr(state_obj, "optimal_for_exchange", None)
        if sync_after is not None:
            status_after["sync_factor"] = sync_after
        if quality_after is not None:
            status_after["quality"] = quality_after
        if cycle_after is not None:
            status_after["cycle_position"] = int(cycle_after)
        if dilation_after is not None:
            status_after["time_dilation"] = dilation_after
        if optimal_after is not None:
            status_after["optimal_for_exchange"] = bool(optimal_after)
    if status_after:
        delta["status_after"] = status_after

    return delta


class KronosTickAdapter:
    """Adapter de `KronoSync` a la interfaz `TickSource`.

    Declarado `is_observer=False` porque el método envuelto muta
    aunque parezca lectura.
    """

    name: str = "kronos"
    dimension: str = "formal_time_phase"
    deterministic: bool = False
    is_observer: bool = False

    def __init__(self, kronos: Any = None) -> None:
        """
        Args:
            kronos: instancia inyectada de `KronoSync`. Si es `None`,
                se resuelve perezosamente vía `get_kronos()` en cada
                `tick()`.
        """
        self._kronos = kronos

    def _resolve(self) -> Any:
        if self._kronos is not None:
            return self._kronos
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        return get_kronos()

    def _read_phase_only(self, kronos: Any) -> Optional[str]:
        """Lectura de fase sin mutar (kronos.phase es atributo público)."""
        return _phase_name(getattr(kronos, "phase", None))

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            phase = None
            try:
                phase = self._read_phase_only(self._resolve())
            except Exception:
                phase = None
            return TickResult(
                source=self.name,
                phase_before=phase,
                phase_after=phase,
                state_delta={},
                warnings=["dry_run_not_supported_yet"],
                duration_ms=0.0,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )

        kronos = self._resolve()

        before_snap = _snapshot_kronos(kronos)
        phase_before = before_snap["phase"]

        warnings: List[str] = []
        errors: List[str] = []
        state_obj: Any = None

        t0 = time.perf_counter()
        try:
            # ANOMALÍA: get_state() llama tick() internamente y muta.
            # No la escondemos; la declaramos en side_effects abajo.
            state_obj = kronos.get_state()
        except Exception as exc:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=phase_before,
                phase_after=self._read_phase_only(kronos),
                state_delta={},
                warnings=warnings,
                errors=[f"kronos_get_state_failed: {type(exc).__name__}: {exc}"],
                duration_ms=duration_ms,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )
        duration_ms = (time.perf_counter() - t0) * 1000.0

        after_snap = _snapshot_kronos(kronos)
        phase_after = after_snap["phase"]

        state_delta = _build_state_delta(before_snap, after_snap, state_obj)

        # measurement: solo numéricos. quality (string) NO va acá; viaja
        # en events. No inventamos campos.
        measurement: Dict[str, float] = {
            "tick_count": float(after_snap["tick_count"]),
            "sync_factor": _safe_float(getattr(state_obj, "sync_factor", None)),
            "phi_pulse": _safe_float(getattr(state_obj, "phi_pulse", after_snap["phi_pulse"])),
            "cycle_position": float(getattr(state_obj, "cycle_position", 0) or 0),
            "time_dilation": _safe_float(getattr(state_obj, "time_dilation", None)),
            "optimal_for_exchange": 1.0 if getattr(state_obj, "optimal_for_exchange", False) else 0.0,
        }

        # events: PHASE_REPORT (siempre que tengamos fase post-tick) +
        # quality como dato categórico que no cabe en measurement.
        events: List[Dict[str, Any]] = []
        if phase_after is not None:
            ev: Dict[str, Any] = {
                "type": "PHASE_REPORT",
                "source": "kronos",
                "phase_before": phase_before,
                "phase_after": phase_after,
            }
            quality_after = _quality_value(getattr(state_obj, "quality", None))
            if quality_after is not None:
                ev["quality"] = quality_after
            events.append(ev)

        # side_effects con verbos canónicos (§10).
        # `get_state()` SIEMPRE invoca `tick()` que SIEMPRE incrementa
        # tick_count, statistics['total_ticks'], statistics['phase_X_time']
        # y recomputa phi_pulse/phase/last_tick.
        side_effects: List[str] = [
            "mutated: kronos.tick_count",
            "mutated: kronos.phi_pulse",
            "mutated: kronos.statistics",
        ]
        if before_snap["phase"] != after_snap["phase"]:
            side_effects.append("mutated: kronos.phase")
        if before_snap["optimal_windows"] != after_snap["optimal_windows"]:
            side_effects.append("mutated: kronos.optimal_windows")

        return TickResult(
            source=self.name,
            phase_before=phase_before,
            phase_after=phase_after,
            state_delta=state_delta,
            events=events,
            warnings=warnings,
            errors=errors,
            duration_ms=duration_ms,
            deterministic=False,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            side_effects=side_effects,
            measurement=measurement,
        )

    def current_phase(self) -> Optional[str]:
        try:
            return self._read_phase_only(self._resolve())
        except Exception:
            return None

    def supports_dry_run(self) -> bool:
        """Kronos no expone `peek()`: no hay forma de simular sin mutar."""
        return False
