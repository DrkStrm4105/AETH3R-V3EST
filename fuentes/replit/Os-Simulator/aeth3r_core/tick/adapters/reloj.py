"""
RelojTickAdapter — envuelve `RelojIndefinido.tick()`.

Por §0 y §C1.1-C-B de `docs/UNIFIED_TICK_SPEC.md`: **el reloj NO es
master clock**. Es una proyección temporal/fásica del kernel. Su
`measurement` es UNA dimensión (`kernel_time_projection`) entre las
muchas que mide el sistema, no LA dimensión fundacional.

Naturaleza del módulo envuelto (`aeth3r_core.aether_kernel_unified.RelojIndefinido`):

- `tick()` MUTA: incrementa `tick_count`, calcula nueva `direction`
  random, actualiza `memory`/`doe`/`boundary`. En el caso límite
  (`boundary < epsilon`) llama `_rewrite()` y emite event
  `RENACIMIENTO`. Otros eventos: `BIFURCACIÓN` (cuando `doe > FEIGENBAUM`)
  y `NORMAL`.
- `get_state()` es read-only honesto (solo lee atributos).
  El adapter lo usa en `dry_run` para reportar telemetría sin mutar.

Por tanto:

- `is_observer = False` (envuelve `tick()`, que muta).
- `deterministic = False` (`random.random()` en `colapso_cuantico`).

Una variante observer (`RelojStateObserver` envolviendo `get_state()`)
es viable y queda anotada para C2 si se confirma necesidad de
scheduler con tick read-only del reloj.

Notas de fase:

- `RelojIndefinido` NO tiene fase enum persistente entre ticks. El
  `event` (NORMAL/BIFURCACIÓN/RENACIMIENTO) es output del tick, no
  estado del reloj. Por eso `phase_before = phase_after = None` en
  el resultado, y el evento del tick viaja en `events` como
  `PHASE_REPORT` con `event` adicional. NO inventamos fase.

NO modifica `aether_kernel_unified.py`. NO toca el endpoint
`/api/reloj/tick`.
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


def _snapshot_reloj(reloj: Any) -> Dict[str, Any]:
    """Lectura pura de los atributos públicos. NO llama tick()."""
    return {
        "tick_count": int(getattr(reloj, "tick_count", 0)),
        "doe": _safe_float(getattr(reloj, "doe", 0.0)),
        "boundary": _safe_float(getattr(reloj, "boundary", 0.0)),
        "memory_length": len(getattr(reloj, "memory", []) or []),
        "last_collapse": getattr(reloj, "last_collapse", None),
    }


def _build_state_delta(
    before: Dict[str, Any], after: Dict[str, Any]
) -> Dict[str, Any]:
    delta: Dict[str, Any] = {}
    for key in ("tick_count", "doe", "boundary", "memory_length", "last_collapse"):
        if before.get(key) != after.get(key):
            delta[key] = {"before": before.get(key), "after": after.get(key)}
    return delta


class RelojTickAdapter:
    """Adapter de `RelojIndefinido` a la interfaz `TickSource`.

    Declarado `is_observer=False` y `deterministic=False`.
    """

    name: str = "reloj"
    dimension: str = "kernel_time_projection"
    deterministic: bool = False
    is_observer: bool = False

    def __init__(self, reloj: Any = None) -> None:
        """
        Args:
            reloj: instancia inyectada de `RelojIndefinido`. Si es
                `None`, se resuelve perezosamente vía
                `get_unified_kernel().reloj` en cada `tick()`.
        """
        self._reloj = reloj

    def _resolve(self) -> Any:
        if self._reloj is not None:
            return self._reloj
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        if not hasattr(kernel, "reloj"):
            raise RuntimeError("RelojIndefinido no inicializado en kernel")
        return kernel.reloj

    def _read_state_safely(self, reloj: Any) -> Dict[str, Any]:
        """Lectura pura vía `get_state()` (no muta)."""
        try:
            return dict(reloj.get_state())
        except Exception:
            return {}

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            measurement: Dict[str, float] = {}
            try:
                state = self._read_state_safely(self._resolve())
                for key in ("tick_count", "doe", "boundary",
                            "memory_length", "feigenbaum_ratio"):
                    if key in state:
                        measurement[key] = _safe_float(state[key])
            except Exception:
                pass
            return TickResult(
                source=self.name,
                phase_before=None,
                phase_after=None,
                state_delta={},
                warnings=["dry_run_not_supported_yet"],
                duration_ms=0.0,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement=measurement,
            )

        reloj = self._resolve()
        before_snap = _snapshot_reloj(reloj)

        warnings: List[str] = []
        errors: List[str] = []
        tick_payload: Dict[str, Any] = {}

        t0 = time.perf_counter()
        try:
            tick_payload = dict(reloj.tick() or {})
        except Exception as exc:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=None,
                phase_after=None,
                state_delta={},
                warnings=warnings,
                errors=[f"reloj_tick_failed: {type(exc).__name__}: {exc}"],
                duration_ms=duration_ms,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )
        duration_ms = (time.perf_counter() - t0) * 1000.0

        after_snap = _snapshot_reloj(reloj)
        state_delta = _build_state_delta(before_snap, after_snap)

        # Lectura derivada (no muta) para enriquecer measurement con
        # `feigenbaum_ratio` que sólo expone get_state().
        post_state = self._read_state_safely(reloj)

        event_name = str(tick_payload.get("event", "")) or None
        direction = tick_payload.get("direction", after_snap["last_collapse"])

        # measurement: solo numéricos reales disponibles. NO inventamos.
        measurement = {
            "tick_count": float(after_snap["tick_count"]),
            "doe": _safe_float(tick_payload.get("doe", after_snap["doe"])),
            "boundary": _safe_float(
                tick_payload.get("boundary", after_snap["boundary"])
            ),
            "memory_length": float(
                tick_payload.get("memory_length", after_snap["memory_length"])
            ),
            "direction": _safe_float(direction),
        }
        if "feigenbaum_ratio" in post_state:
            measurement["feigenbaum_ratio"] = _safe_float(
                post_state["feigenbaum_ratio"]
            )

        # events: PHASE_REPORT siempre con el `event` del tick. event
        # categórico (NORMAL/BIFURCACIÓN/RENACIMIENTO) NO va en
        # measurement (no es float); viaja acá.
        events: List[Dict[str, Any]] = []
        if event_name:
            events.append({
                "type": "PHASE_REPORT",
                "source": "reloj",
                "phase_before": None,
                "phase_after": None,
                "event": event_name,
                "direction": (
                    int(direction) if isinstance(direction, (int, float))
                    else direction
                ),
            })

        # side_effects con verbos canónicos (§10).
        side_effects: List[str] = [
            "mutated: reloj.tick_count",
            "mutated: reloj.last_collapse",
            "mutated: reloj.doe",
            "mutated: reloj.boundary",
        ]
        if event_name == "RENACIMIENTO":
            # _rewrite() resetea memory/doe/boundary
            side_effects.append("triggered: reloj.rewrite")
            side_effects.append("mutated: reloj.memory")
        else:
            side_effects.append("appended: reloj.memory")
            if event_name == "BIFURCACIÓN":
                side_effects.append("triggered: reloj.bifurcation")

        return TickResult(
            source=self.name,
            phase_before=None,
            phase_after=None,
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
        """Reloj NO tiene fase enum persistente entre ticks."""
        return None

    def supports_dry_run(self) -> bool:
        """No puede simular `tick()` sin mutar (random + side effects)."""
        return False
