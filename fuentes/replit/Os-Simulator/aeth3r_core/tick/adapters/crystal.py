"""
CrystalTickAdapter — envuelve `TimeCrystalEngine.tick()` bajo `TickSource`.

Dimensión: `harmonic_resonance` (alineaciones de ciclos coprimos 3,5,7,11).

NO modifica `aeth3r_core.time_crystal`. Solo envuelve.

Inputs soportados (`ctx.inputs`):
    ticks: int = 1, rango [1, 100]. Equivalente al body del endpoint
           `POST /api/crystal/tick`. El adapter ejecuta `tick()` en
           bucle `ticks` veces y agrega los `CrystalEvent` resultantes.

Determinismo:
    `TimeCrystalEngine.tick()` es determinista puro: módulo aritmético
    sobre ciclos coprimos. La única fuente de no-determinismo es
    `time.time()` dentro de `CrystalEvent.timestamp`, que NO afecta la
    detección de resonancia. Lo aislamos en el evento serializado pero
    el `state_delta` (`tick_count`, niveles de resonancia) es 100%
    determinista.

dry_run:
    Igual que wallet: `tick()` muta `tick_count`, `crystal_log` y
    posiblemente `crystal_memory`. C1.1-A devuelve warning explícito
    `dry_run_not_supported_yet`. C1.2 evaluará si vale la pena un modo
    simulación real (calculando próximas resonancias sin mutar).
"""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


_TICKS_MIN = 1
_TICKS_MAX = 100
_TICKS_DEFAULT = 1


def _resolve_batch_size(inputs: Dict[str, Any]) -> int:
    """
    Resuelve `inputs["ticks"]` con el mismo contrato que el endpoint
    `POST /api/crystal/tick`: int, default 1, clampeado a [1, 100].
    """
    raw = inputs.get("ticks", _TICKS_DEFAULT)
    try:
        n = int(raw)
    except (TypeError, ValueError):
        n = _TICKS_DEFAULT
    if n < _TICKS_MIN:
        return _TICKS_MIN
    if n > _TICKS_MAX:
        return _TICKS_MAX
    return n


def _serialize_event(event: Any) -> Dict[str, Any]:
    """Convierte un `CrystalEvent` a dict serializable."""
    level = getattr(event, "level", None)
    return {
        "tick": getattr(event, "tick", None),
        "resonances": list(getattr(event, "resonances", []) or []),
        "level": getattr(level, "name", str(level) if level is not None else None),
        "phase_state": dict(getattr(event, "phase_state", {}) or {}),
        "timestamp": getattr(event, "timestamp", None),
        "message": getattr(event, "message", None),
        "harmonic_frequency": getattr(event, "harmonic_frequency", None),
    }


def _format_phase(phase_dict: Dict[str, float]) -> str:
    """Stringify del dict de fase para `phase_before`/`phase_after`."""
    if not phase_dict:
        return ""
    parts = [f"{k}={v:.4f}" for k, v in sorted(phase_dict.items())]
    return ",".join(parts)


class CrystalTickAdapter:
    """Adapter del time crystal a la interfaz `TickSource`."""

    name: str = "crystal"
    dimension: str = "harmonic_resonance"
    deterministic: bool = True
    is_observer: bool = False

    def __init__(self, engine: Any) -> None:
        """
        Args:
            engine: instancia de `aeth3r_core.time_crystal.TimeCrystalEngine`.
        """
        self._engine = engine

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            return TickResult(
                source=self.name,
                phase_before=self._safe_phase_str(),
                phase_after=self._safe_phase_str(),
                state_delta={},
                warnings=["dry_run_not_supported_yet"],
                duration_ms=0.0,
                deterministic=True,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={"batch_size": float(_resolve_batch_size(ctx.inputs))},
            )

        batch_size = _resolve_batch_size(ctx.inputs)
        tick_count_before = int(getattr(self._engine, "tick_count", 0))
        log_size_before = len(getattr(self._engine, "crystal_log", []))
        mem_size_before = len(getattr(self._engine, "crystal_memory", {}))
        phase_before_str = self._safe_phase_str()

        events_serialized = []
        crystallized = False
        resonance_count = 0

        t0 = time.perf_counter()
        for _ in range(batch_size):
            event = self._engine.tick()
            if event is None:
                continue
            events_serialized.append(_serialize_event(event))
            resonances = getattr(event, "resonances", []) or []
            resonance_count += len(resonances)
            level_name = getattr(getattr(event, "level", None), "name", "")
            if level_name == "GRAND":
                crystallized = True
        duration_ms = (time.perf_counter() - t0) * 1000.0

        tick_count_after = int(getattr(self._engine, "tick_count", 0))
        log_size_after = len(getattr(self._engine, "crystal_log", []))
        mem_size_after = len(getattr(self._engine, "crystal_memory", {}))
        phase_after_str = self._safe_phase_str()

        state_delta: Dict[str, Any] = {
            "tick_count": {"before": tick_count_before, "after": tick_count_after},
        }
        if log_size_after != log_size_before:
            state_delta["crystal_log_size"] = {
                "before": log_size_before,
                "after": log_size_after,
            }
        if mem_size_after != mem_size_before:
            state_delta["crystal_memory_size"] = {
                "before": mem_size_before,
                "after": mem_size_after,
            }

        side_effects = ["mutated: crystal.tick_count"]
        if log_size_after != log_size_before:
            side_effects.append("appended: crystal_log")
        if mem_size_after != mem_size_before:
            side_effects.append("appended: crystal_memory")
        if crystallized:
            side_effects.append("triggered: _crystallize_epoch")

        measurement: Dict[str, float] = {
            "tick_count": float(tick_count_after),
            "events_generated": float(len(events_serialized)),
            "resonance_count": float(resonance_count),
            "batch_size": float(batch_size),
        }

        return TickResult(
            source=self.name,
            phase_before=phase_before_str,
            phase_after=phase_after_str,
            state_delta=state_delta,
            events=events_serialized,
            warnings=[],
            errors=[],
            duration_ms=duration_ms,
            deterministic=True,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            side_effects=side_effects,
            measurement=measurement,
        )

    def current_phase(self) -> Optional[str]:
        """Fase actual derivada de `engine.get_phase()`."""
        return self._safe_phase_str() or None

    def supports_dry_run(self) -> bool:
        """C1.1-A: no soporta dry-run real."""
        return False

    def _safe_phase_str(self) -> str:
        """Lectura defensiva de la fase del engine."""
        try:
            phase_dict = self._engine.get_phase()
            if isinstance(phase_dict, dict):
                return _format_phase(phase_dict)
        except Exception:
            pass
        return ""
